"""Makes the mods out of this folder and YOUR OWN game files, and installs them. Nothing from the game is in this repository: everything that belongs to the game is read from the copy that Savage Wind unpacked on this computer.
python mods/build.py                     makes and installs all three (first time about 10 minutes)
python mods/build.py car shrine menu     only these        --no-install   make only        --fresh   also make the slow parts again        --game "C:\\path\\to\\Savage Wind"   where it is (only needed once)
python mods/build.py remake              room.blend, to change the shrine by hand       python mods/build.py look      pictures of the whole way through it"""
import sys,subprocess,importlib,importlib.util,time; from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; KIT=ROOT/'modkit'; CAR,SHRINE,MENU=HERE/'car',HERE/'car_shrine',HERE/'mob_spawner'; FRESH=False
sys.stdout.reconfigure(encoding='utf-8',errors='replace'); sys.path.insert(0,str(KIT/'lib'))
def say(t): print('\n== '+t,flush=True)
def run(a,cwd):
    r=subprocess.run([str(x) for x in a],cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if r.returncode: print((r.stdout+'\n'+r.stderr)[-3500:]); raise SystemExit(f'\nStopped at: {Path(str(a[-1])).name if len(a)<4 else " ".join(str(x) for x in a[1:6])}   (folder {cwd.name}). Nothing was installed.')
    return r.stdout
def py(cwd,*a): return run([sys.executable,*a],cwd)
def kit(cwd,*a): return py(cwd,KIT/'kit.py',*a)
def blender(cwd,*a): import paths; return run([paths.blender(),'-b',*a],cwd)
def script(f,*a): return ['--python-exit-code','1','-P',f,*(['--',*a] if a else [])]
def old(out,*src):
    """must 'out' be made again? yes if it is missing or older than what it is made from"""
    return FRESH or not out.exists() or any(s.exists() and s.stat().st_mtime>out.stat().st_mtime for s in src)
KIT_URL='https://github.com/Smartdude400/savage-wind-mod-toolkit'; KIT_TAG='v1.0.1'
def get_kit():
    """the modkit these mods are built with: next to this folder, or downloaded from its own repository"""
    if (KIT/'kit.py').exists(): return
    import shutil; near=ROOT.parent/'savage-wind-mod-toolkit/modkit'
    if (near/'kit.py').exists(): say('Taking the modkit from '+str(near)); shutil.copytree(near,KIT,ignore=lambda d,L:{x for x in L if x in('__pycache__','drafts','target') or Path(d)==near and x in('cache','bench','backups','combine','settings.json','MY_NOTES.md')}); return
    import urllib.request,urllib.error,zipfile,io; u=f'{KIT_URL}/archive/refs/tags/{KIT_TAG}.zip'; say('Downloading the modkit: '+u)
    try: b=urllib.request.urlopen(u,timeout=60).read()
    except (urllib.error.URLError,TimeoutError) as e: raise SystemExit(f'That did not work ({e}).\nDownload it by hand from {KIT_URL} and put its folder "modkit" into {ROOT}')
    tmp=ROOT/'modkit.part'; shutil.rmtree(tmp,ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for n in z.namelist():
            p=n.split('/',1)[1] if '/' in n else ''
            if p.startswith('modkit/') and not p.endswith('/') and '..' not in p: f=tmp/p[7:]; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(z.read(n))
    tmp.rename(KIT)
def check(game=None):
    get_kit(); sys.path_importer_cache.clear()          # the kit's folder may have been missing when Python started
    need=[n for m,n in(('numpy','numpy'),('scipy','scipy'),('PIL','pillow'),('capstone','capstone')) if importlib.util.find_spec(m) is None]
    if need: raise SystemExit('Some Python packages are missing. Run this, then start again:\n  python -m pip install '+' '.join(need))
    import setup
    import paths
    if not game and not (paths.GAME/'savagewind.exe').exists() and not setup.candidates() and sys.stdin.isatty(): game=input('\nWhere is Savage Wind? Paste its folder here and press Enter: ').strip().strip('"')
    if not setup.run([game] if game else []): raise SystemExit('\nSomething is missing, see above. If Savage Wind is somewhere else:  python mods/build.py --game "C:\\path\\to\\Savage Wind"')
    importlib.reload(paths); b=paths.blender()
    if not b or not b.exists(): raise SystemExit('Blender is needed (free, https://www.blender.org). If it is installed in an unusual place, put its path into modkit/settings.json as "blender".')
def menu():
    say('Mod menu'); py(MENU,'build.py'); return MENU/'mod/Mob Spawner'
def skeleton():
    """Link's skeleton from the user's own game: the moves are worked out on it"""
    out=CAR/'data/link_rest.npz'
    if not old(out): return
    import player,numpy as np; b=CAR/'data/link_base.blend'; b.unlink(missing_ok=True); D=player.new(b,['Lsword_Lockon_Wait']); np.savez(out,rest=D.out['rest'],names=np.array([n for n,_ in D.meta['bones']]),par=np.array([p for _,p in D.meta['bones']]))
def car():
    D,T=CAR/'data',CAR/'textures'; [x.mkdir(exist_ok=True) for x in(D,T)]; glb=next((CAR/'download').glob('*.glb')); o=CAR/'car_original.blend'
    say('Car: the model')
    if old(o): blender(CAR,'--factory-startup',*script('import_car.py'))
    if old(D/'tex',o): blender(CAR,o,*script('uvs.py'))
    if old(T/'Car_Spm.png',CAR/'atlas.py'): py(CAR,'atlas.py')
    if old(CAR/'car.blend',o,CAR/'car_build.py',T/'Car_Spm.png'): blender(CAR,o,*script('car_build.py'))
    if old(D/'car.npz',CAR/'car.blend'): blender(CAR,CAR/'car.blend',*script(KIT/'blender_export.py',D/'car.npz',*[f'{p}={p}' for p in('body','door','steer','wheel_fl','wheel_fr','wheel_rl','wheel_rr')]))
    say("Car: Link's moves, on the skeleton from your game"); skeleton(); m=D/'Player_Fastback_Animation.sbfres'
    if old(D/'motions.npz',CAR/'motions.py',D/'link_rest.npz'): py(CAR,'motions.py')
    if old(CAR/'car_animation.blend',D/'motions.npz',CAR/'scene_build.py',CAR/'car.blend'): blender(CAR,CAR/'car.blend',*script('scene_build.py'))
    if old(m,CAR/'car_animation.blend'): kit(CAR,'link','export','car_animation.blend',m,*[f'Car_{n}' for n in('Enter','Lean','Drive','Left','Right','Back','Exit')])
    say('Car: the mod'); py(CAR,'build.py'); return CAR/'mod/Fastback Car'
def shrine():
    D,T=SHRINE/'data',SHRINE/'textures'; [(SHRINE/x).mkdir(exist_ok=True) for x in('data','textures','pictures')]; k=KIT/'cache/shrine_kit/kit.pkl'
    if not (CAR/'data/car.npz').exists(): car()
    if old(k): say('Shrine: taking the building blocks out of your game (a few minutes, only once)'); print(py(SHRINE,'blocks.py').strip())
    say('Shrine: pictures and forecourt')
    if old(T/'Apron_Nrm.png',SHRINE/'atlas.py'): py(SHRINE,'atlas.py')
    if old(SHRINE/'apron.blend',SHRINE/'apron_build.py'): blender(SHRINE,'--factory-startup',*script('apron_build.py'))
    if old(D/'apron.npz',SHRINE/'apron.blend'): blender(SHRINE,SHRINE/'apron.blend',*script(KIT/'blender_export.py',D/'apron.npz','apron=apron','apron_far=apron','collision=collision'))
    if old(T/'rune.png',SHRINE/'rune_icon.py',CAR/'data/car.npz'): py(SHRINE,'rune_icon.py')
    b=SHRINE/'room.blend'          # only there if you made it to change the room (remake.cmd)
    if b.exists() and old(D/'room.json',b): say('Shrine: your changes from room.blend'); blender(SHRINE,b,*script('room_export.py'))
    say('Shrine: the room (the light is worked out in Blender, a few minutes the first time)'); py(SHRINE,'build.py'); return SHRINE/'mod/Fastback Shrine'
def remake():
    """room.blend from plan.py and room_layout.py, to change the room by hand"""
    if not (KIT/'cache/shrine_kit/kit.pkl').exists(): py(SHRINE,'blocks.py')
    blender(SHRINE,'--factory-startup',*script('room_build.py')); print('made',SHRINE/'room.blend')
def look():
    """searches the room for gaps and takes pictures at Link's height along the whole way"""
    print(py(SHRINE,'holes.py').strip()); py(SHRINE,'walk_data.py'); print(blender(SHRINE,'--factory-startup',*script('walk.py','pictures','holes')).strip()[-600:]); py(SHRINE,'sheets.py'); print('pictures:',SHRINE/'pictures')
WHAT={'menu':menu,'car':car,'shrine':shrine}
def main(a):
    global FRESH
    a=list(a); game=a.pop(a.index('--game')+1) if '--game' in a[:-1] else None; keep='--no-install' in a; FRESH='--fresh' in a; names=[x for x in a if x[:2]!='--']
    if set(names)-set(WHAT)-{'remake','look'}: raise SystemExit(__doc__)
    t=time.time(); check(game); import bench
    if bench.running(): raise SystemExit('\nSavage Wind is open. Close it first.')
    if 'remake' in names: return remake()
    if 'look' in names: return look()
    made=[WHAT[n]() for n in WHAT if n in(names or WHAT)]
    if not keep:
        for m in made: say('Installing '+m.name); print(kit(ROOT,'install',m).strip())
        say('Checking'); print(kit(ROOT,'doctor').strip())
    say(f'Finished in {(time.time()-t)/60:.0f} min. '+('The mods are in the folders "mod".' if keep else 'Start Savage Wind and play.'))
if __name__=='__main__': main(sys.argv[1:])
