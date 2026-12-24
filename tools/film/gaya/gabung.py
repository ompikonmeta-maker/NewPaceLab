"""Frames 00000.jpg.. (30 fps) -> mp4: python gabung.py DIR OUT.mp4 [crf]"""
import sys,subprocess,imageio_ffmpeg
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-framerate','30','-i',sys.argv[1]+'/%05d.jpg','-c:v','libx264','-preset','slow','-crf',sys.argv[3] if len(sys.argv)>3 else '23','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],check=True)
