# klipmp4.py DIR [name...]  -> kl/NAME_0000.jpg ... to DIR/tembus-NAME.mp4 (all four clips when no name is given)
import subprocess,imageio_ffmpeg,sys
D=sys.argv[1]; ff=imageio_ffmpeg.get_ffmpeg_exe()
for k in sys.argv[2:] or('rs2','pr2','rsi','bdr'):
    subprocess.run([ff,'-y','-loglevel','error','-framerate','24','-i',f'kl/{k}_%04d.jpg','-c:v','libx264','-preset','slow','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',f'{D}/tembus-{k}.mp4'],check=True)
