import subprocess,imageio_ffmpeg,sys
D=sys.argv[1]; ff=imageio_ffmpeg.get_ffmpeg_exe()
for k in('ras','pra','rsi','bdr'):
    subprocess.run([ff,'-y','-loglevel','error','-framerate','24','-i',f'kl/{k}_%04d.jpg','-c:v','libx264','-preset','slow','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',f'{D}/tembus-{k}.mp4'],check=True)
