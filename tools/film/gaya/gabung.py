"""Frames 00000.jpg.. (30 fps) -> mp4: python gabung.py DIR OUT.mp4 [crf]"""
import sys,subprocess,imageio_ffmpeg
B='bt709'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-framerate','30','-i',sys.argv[1]+'/%05d.jpg',
 '-vf','scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_range','tv','-colorspace',B,'-color_primaries',B,'-color_trc',B,
 '-c:v','libx264','-preset','slow','-crf',sys.argv[3] if len(sys.argv)>3 else '23','-movflags','+faststart',sys.argv[2]],check=True)
