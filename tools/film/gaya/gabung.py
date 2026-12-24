"""Frames 00000.jpg.. (30 fps) -> mp4: python gabung.py DIR OUT.mp4 [crf]
DIR with parts 1..9 inside (bagian.sh with BG=DIR) -> the whole film, parts in order"""
import sys,os,glob,subprocess,tempfile,imageio_ffmpeg
B='bt709'; D=sys.argv[1]
if os.path.isdir(D+'/1'):
    T=tempfile.TemporaryDirectory(); F=[f for n in range(1,10) for f in sorted(glob.glob(f'{D}/{n}/[0-9]*.jpg'))]
    for i,f in enumerate(F): os.symlink(os.path.abspath(f),f'{T.name}/{i:05d}.jpg')
    print(len(F),'gambar'); D=T.name
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-framerate','30','-i',D+'/%05d.jpg',
 '-vf','scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_range','tv','-colorspace',B,'-color_primaries',B,'-color_trc',B,
 '-c:v','libx264','-preset','slow','-crf',sys.argv[3] if len(sys.argv)>3 else '23','-movflags','+faststart',sys.argv[2]],check=True)
