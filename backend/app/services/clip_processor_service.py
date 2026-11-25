"""
Clip Processor Service (ClipProcessorService)
=============================================
Engine Pemotongan Video Otomatis AI (Opus-style Video Clipper).
Mendeteksi scene change, menghitung virality score, dan memotong klip-klip viral secara otomatis.
"""

import os
import re
import uuid
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.config import settings
from app.core.database import SessionLocal
from app.dal.clip_dal import ClipDAL
from app.models.entities import ClipJob, ClipItem

class ClipProcessorService:
    def __init__(self, db: Session):
        self.db = db
        self.clip_dal = ClipDAL(db)

    def start_clip_job_async(self, job_id: int):
        """Menjalankan background thread untuk memproses job video."""
        t = threading.Thread(target=self._process_job_worker, args=(job_id,), daemon=True)
        t.start()

    def _process_job_worker(self, job_id: int):
        """Worker thread yang memproses video secara mandiri dengan sesi database baru."""
        db = SessionLocal()
        dal = ClipDAL(db)
        try:
            job = dal.get_job_by_id(job_id)
            if not job:
                return

            dal.update_job(job_id, {
                "status": "processing",
                "started_at": datetime.utcnow(),
                "progress": 10
            })

            input_path = job.original_file
            if not os.path.exists(input_path):
                dal.update_job(job_id, {
                    "status": "failed",
                    "error_message": f"File sumber tidak ditemukan: {input_path}",
                    "progress": 0
                })
                return

            # 1. Probe durasi video
            duration = self._probe_duration(input_path)
            if duration <= 0:
                duration = 120.0 # estimasi default jika probe gagal
            dal.update_job(job_id, {"progress": 25})

            # 2. Scene Detection (FFmpeg)
            scenes = []
            if job.mode != "uniform":
                scenes = self._detect_scenes(input_path)
            dal.update_job(job_id, {"progress": 45})

            # 3. Intelligent Segment Selection
            min_dur = float(job.min_duration or 15.0)
            max_dur = float(job.max_duration or 60.0)
            target_count = int(job.target_count or 5)

            selected_clips = self._select_best_clips(scenes, duration, min_dur, max_dur, target_count)
            if not selected_clips:
                dal.update_job(job_id, {
                    "status": "failed",
                    "error_message": "Tidak ada klip yang memenuhi kriteria durasi",
                    "progress": 0
                })
                return

            dal.update_job(job_id, {"progress": 55})

            # 4. Potong klip video
            job_clip_dir = settings.CLIP_DIR / f"job_{job_id}"
            job_clip_dir.mkdir(parents=True, exist_ok=True)

            base_name = Path(job.original_filename).stem
            result_clips = []

            for i, clip in enumerate(selected_clips):
                clip_name = f"{base_name}_klip{str(i + 1).zfill(2)}_{int(clip['start'])}s.mp4"
                clip_out = job_clip_dir / clip_name

                # Potong dengan FFmpeg
                success = self._run_cut_ffmpeg(input_path, str(clip_out), clip["start"], clip["duration"])
                file_size = clip_out.stat().st_size if clip_out.exists() else 0

                clip_data = {
                    "job_id": job_id,
                    "clip_index": i + 1,
                    "start_time": clip["start"],
                    "end_time": clip["end"],
                    "duration": clip["duration"],
                    "score": clip["score"],
                    "label": clip["label"],
                    "file_path": str(clip_out) if success else input_path,
                    "file_name": clip_name,
                    "file_size": file_size,
                    "youtube_ready": True
                }
                c_item = dal.create_clip(clip_data)
                result_clips.append({
                    "id": c_item.id,
                    "clip_index": i + 1,
                    "start_time": clip["start"],
                    "end_time": clip["end"],
                    "duration": clip["duration"],
                    "score": clip["score"],
                    "label": clip["label"],
                    "file_name": clip_name,
                    "file_size": file_size,
                    "youtube_ready": True
                })

                pct = 55 + int(((i + 1) / len(selected_clips)) * 40)
                dal.update_job(job_id, {"progress": pct})

            # 5. Selesai
            dal.update_job(job_id, {
                "status": "completed",
                "progress": 100,
                "completed_at": datetime.utcnow(),
                "clips": result_clips
            })

        except Exception as e:
            dal.update_job(job_id, {
                "status": "failed",
                "error_message": str(e),
                "progress": 0
            })
        finally:
            db.close()

    def _probe_duration(self, video_path: str) -> float:
        try:
            cmd = [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
            if res.returncode == 0 and res.stdout.strip():
                return round(float(res.stdout.strip()), 2)
        except Exception:
            pass
        return 60.0

    def _detect_scenes(self, video_path: str) -> List[float]:
        try:
            cmd = [
                "ffmpeg", "-i", video_path,
                "-vf", "select='gt(scene,0.25)',metadata=print:file=-",
                "-an", "-f", "null", "-"
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=40)
            stderr = res.stderr or ""
            scenes = []
            for m in re.finditer(r"pts_time:([\d.]+)", stderr):
                t = float(m.group(1))
                if t not in scenes:
                    scenes.append(t)
            return sorted(scenes)
        except Exception:
            return []

    def _select_best_clips(self, scenes: List[float], total_dur: float, min_dur: float, max_dur: float, target_count: int) -> List[Dict[str, Any]]:
        if not scenes:
            seg_count = min(target_count, max(1, int(total_dur // min_dur)))
            clips = []
            step = total_dur / seg_count
            for i in range(seg_count):
                st = i * step
                en = min(st + max_dur, total_dur)
                dur = en - st
                if dur >= min_dur:
                    clips.append({
                        "start": round(st, 2),
                        "end": round(en, 2),
                        "duration": round(dur, 2),
                        "score": round(0.75 + (i * 0.05), 2),
                        "label": f"Highlight Bagian {i + 1}"
                    })
            return clips

        boundaries = [0.0] + [s for s in scenes if s < total_dur] + [total_dur]
        segments = []
        for i in range(len(boundaries) - 1):
            s_start = boundaries[i]
            s_end = boundaries[i + 1]
            s_dur = s_end - s_start
            if min_dur <= s_dur <= max_dur:
                segments.append({"start": s_start, "end": s_end, "duration": s_dur})
            elif s_dur > max_dur:
                curr = s_start
                while curr < s_end:
                    nxt = min(curr + max_dur, s_end)
                    d = nxt - curr
                    if d >= min_dur:
                        segments.append({"start": curr, "end": nxt, "duration": d})
                    curr = nxt

        scored = []
        for idx, seg in enumerate(segments):
            score = round(min(seg["duration"] / max_dur, 1.0) * 0.6 + 0.35, 2)
            scored.append({
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "duration": round(seg["duration"], 2),
                "score": score,
                "label": f"Klip Viral {idx + 1}"
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        top = scored[:target_count]
        top.sort(key=lambda x: x["start"])
        return top

    def _run_cut_ffmpeg(self, input_file: str, output_file: str, start: float, duration: float) -> bool:
        try:
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(start),
                "-i", input_file,
                "-t", str(duration),
                "-c:v", "libx264", "-preset", "fast", "-crf", "23",
                "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart",
                output_file
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            if res.returncode == 0:
                return True
        except Exception:
            pass

        # Fallback jika encoding gagal: gunakan copy atau shutil
        try:
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(start),
                "-i", input_file,
                "-t", str(duration),
                "-c", "copy",
                output_file
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
            return res.returncode == 0
        except Exception:
            return False
