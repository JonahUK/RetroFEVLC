import argparse
import errno
import glob
import os
import shutil
import sys

def copytree(src, dst):
  if os.path.isdir(src):
      if not os.path.exists(dst):
          mkdir_p(dst)
      for name in os.listdir(src):
          copytree(os.path.join(src, name),
                   os.path.join(dst, name))
  else:
      print("COPY: " + dst)
      shutil.copyfile(src, dst)
      
def mkdir_p(path):
  print("CREATE: " + path)
  try:
    os.makedirs(path)
    
  except OSError as exception:
    if exception.errno != errno.EEXIST:
      raise
#todo: this script needs to be broken up into multiple methods 
#      and should be ported to be more like a class

#####################################################################
# Parse arguments
#####################################################################
parser = argparse.ArgumentParser(description='Bundle up some RetroFE common files.')
parser.add_argument('--os', choices=['windows','linux','mac'], required=True, help='Operating System (windows or linux or mac)')
parser.add_argument('--build', default='full', help='Define what contents to package (full, core, engine, layout, none')
parser.add_argument('--clean', action='store_true', help='Clean the output directory')
parser.add_argument('--compiler', help='Compiler to use (vs, mingw, gcc')

parser.add_argument('--vlc-x64', action='store_true', help='Package the Windows x64 LibVLC build')
parser.add_argument('--build-dir', help='CMake build directory (e.g. RetroFE/Build-Search-x64); default: Build-Search-x64 when present, otherwise Build-VLC-x64')
parser.add_argument('--runtime-core', help='Optional existing known-good x64 core directory used only to supply missing DLLs')
args = parser.parse_args()

#####################################################################
# Determine base path os to build
#####################################################################
base_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
common_path = os.path.join(base_path, 'Package', 'Environment', 'Common')
os_path = None

if args.os == 'windows':
  os_path = os.path.join(base_path, 'Package', 'Environment', 'Windows')
  
elif args.os == 'linux':
  os_path = os.path.join(base_path, 'Package', 'Environment', 'Linux')

elif args.os == 'mac':
  os_path = os.path.join(base_path, 'Package', 'Environment', 'MacOS')

#####################################################################
# Copy layers, artwork, config files, etc for the given os
#####################################################################
output_path = os.path.join(base_path, 'Artifacts', args.os, 'RetroFE')

if os.path.exists(output_path) and args.clean:
  # Preserve existing collections, media and settings. --clean now refreshes
  # package files in place; it never destroys a populated RetroFE installation.
  print('SAFE CLEAN: preserving existing runtime, collections, media and settings')


if args.build != 'none' and not os.path.exists(output_path):
  os.makedirs(output_path)

if args.build == 'full':
  collection_path = os.path.join(output_path, 'collections')
  copytree(common_path, output_path)
  if args.os == 'windows' and args.vlc_x64:
    for name in os.listdir(os_path):
      if name.lower() != 'core':
        copytree(os.path.join(os_path, name),
                 os.path.join(output_path, name))
  else:
    copytree(os_path, output_path)
  
  mkdir_p(os.path.join(output_path, 'meta', 'mamelist'))
  
  dirs = [d for d in os.listdir(collection_path) if os.path.isdir(os.path.join(collection_path, d))]
  for collection in dirs:
    if not collection.startswith('_'):
     mkdir_p(os.path.join(output_path, 'collections', collection, 'roms'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'artwork_front'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'artwork_back'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'medium_back'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'medium_front'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'bezel'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'logo'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'screenshot'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'screentitle'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'medium_artwork', 'video'))
     mkdir_p(os.path.join(output_path, 'collections', collection, 'system_artwork'))
 
elif args.build == 'layout':
  layout_dest_path = os.path.join(output_path, 'layouts')
  layout_common_path = os.path.join(common_path, 'layouts')
  layout_os_path = os.path.join(os_path, 'layouts')
  
  if not os.path.exists(layout_dest_path):
    os.makedirs(layout_dest_path)

  if os.path.exists(layout_common_path):
    copytree(layout_common_path, layout_dest_path)
    
  if os.path.exists(layout_os_path):
    copytree(layout_os_path, layout_dest_path)

#####################################################################
# Copy retrofe executable
#####################################################################
if args.os == 'windows':
  if args.build == 'full' or args.build == 'core' or args.build == 'engine':
    # copy retrofe.exe to core folder
    if(hasattr(args, 'compiler') and args.compiler == 'mingw'):
      src_exe = os.path.join(base_path, 'RetroFE', 'Build', 'retrofe.exe')
    else:
      src_exe = os.path.join(base_path, 'RetroFE', 'Build-x64', 'Release', 'retrofe.exe')
      
    if args.vlc_x64:
      build_dir = args.build_dir
      if not build_dir:
        candidates = [os.path.join(base_path, 'RetroFE', 'Build-Search-x64'),
                      os.path.join(base_path, 'RetroFE', 'Build-VLC-x64')]
        build_dir = next((d for d in candidates if os.path.isfile(os.path.join(d, 'Release', 'retrofe.exe'))), candidates[0])
      src_exe = os.path.join(os.path.abspath(build_dir), 'Release', 'retrofe.exe')
      if not os.path.isfile(src_exe):
        raise RuntimeError('Built x64 executable missing: ' + src_exe)

    core_path = os.path.join(output_path, 'core')
    
    # create the core folder
    if not os.path.exists(core_path):
      os.makedirs(core_path)
      
    # copy retrofe.exe
    shutil.copy(src_exe, core_path)

    if args.vlc_x64:
      runtime_path = os.path.dirname(src_exe)

      def pe_machine(path):
        # Reject 32-bit DLLs (the original packaging failure).
        import struct
        try:
          with open(path, 'rb') as f:
            if f.read(2) != b'MZ':
              return None
            f.seek(0x3c)
            off = struct.unpack('<I', f.read(4))[0]
            f.seek(off)
            if f.read(4) != b'PE\0\0':
              return None
            return struct.unpack('<H', f.read(2))[0]
        except (OSError, struct.error):
          return None

      def stage_dll(path):
        machine = pe_machine(path)
        if machine != 0x8664:
          raise RuntimeError('Not an x64 Windows DLL: ' + path + ' (PE machine: ' + str(machine) + ')')
        shutil.copy2(path, os.path.join(core_path, os.path.basename(path)))
        print('x64 DLL: ' + os.path.basename(path) + ' <- ' + path)


      # Never package SDL2 DLLs from the build output.
      for dll in glob.glob(os.path.join(runtime_path, '*.dll')):
        if os.path.basename(dll).lower().startswith('sdl2'):
          print('Skipping legacy SDL2 DLL: ' + dll)
          continue
        stage_dll(dll)

      # Stage SDL3 runtime DLLs only from their designated x64 packages.
      # Existing output files and --runtime-core cannot override these sources.
      thirdparty = os.path.join(base_path, 'RetroFE', 'ThirdParty')
      required_sources = [
          ('SDL3.dll', 'SDL3-3.4.22/lib/x64/SDL3.dll'),
          ('SDL3_image.dll', 'SDL3_image-3.4.10/lib/x64/SDL3_image.dll'),
          ('SDL3_mixer.dll', 'SDL3_mixer-3.2.6/lib/x64/SDL3_mixer.dll'),
          ('SDL3_ttf.dll', 'SDL3_ttf-3.2.2/lib/x64/SDL3_ttf.dll'),
          ('libavif-16.dll', 'SDL3_image-3.4.10/lib/x64/optional/libavif-16.dll'),
          ('libpng16-16.dll', 'SDL3_image-3.4.10/lib/x64/optional/libpng16-16.dll'),
          ('libtiff-6.dll', 'SDL3_image-3.4.10/lib/x64/optional/libtiff-6.dll'),
          ('libwebp-7.dll', 'SDL3_image-3.4.10/lib/x64/optional/libwebp-7.dll'),
          ('libwebpdemux-2.dll', 'SDL3_image-3.4.10/lib/x64/optional/libwebpdemux-2.dll'),
          ('libwebpmux-3.dll', 'SDL3_image-3.4.10/lib/x64/optional/libwebpmux-3.dll'),
          ('libgme.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libgme.dll'),
          ('libogg-0.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libogg-0.dll'),
          ('libopus-0.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libopus-0.dll'),
          ('libopusfile-0.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libopusfile-0.dll'),
          ('libwavpack-1.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libwavpack-1.dll'),
          ('libxmp.dll', 'SDL3_mixer-3.2.6/lib/x64/optional/libxmp.dll'),
          ('zlib.dll', 'zlib-x64/bin/zlib.dll'),
      ]

      for name, relative_source in required_sources:
        source = os.path.join(thirdparty, *relative_source.split('/'))
        if not os.path.isfile(source):
          raise RuntimeError('Missing required SDL3 runtime DLL source: ' + source)
        stage_dll(source)

      # Remove any stale SDL2 runtime DLLs already present in the package core.
      for filename in os.listdir(core_path):
        if filename.lower().startswith('sdl2') and filename.lower().endswith('.dll'):
          stale_path = os.path.join(core_path, filename)
          os.remove(stale_path)
          print('Removed stale SDL2 DLL from package: ' + stale_path)
      plugins_src = os.path.join(runtime_path, 'plugins')
      plugins_dst = os.path.join(core_path, 'plugins')

      if not os.path.isdir(plugins_src):
        raise RuntimeError('VLC plugins directory not found: ' + plugins_src)

      shutil.copytree(plugins_src, plugins_dst, dirs_exist_ok=True)
#    third_party_path = os.path.join(base_path, 'RetroFE', 'ThirdParty')
        
elif args.os == 'linux':
  if args.build == 'full' or args.build == 'core' or args.build == 'engine':
    src_exe = os.path.join(base_path, 'RetroFE', 'Build', 'retrofe')
    shutil.copy(src_exe, output_path)

elif args.os == 'mac':
  if args.build == 'full' or args.build == 'core' or args.build == 'engine':
    src_exe = os.path.join(base_path, 'RetroFE', 'Build', 'retrofe')
    shutil.copy(src_exe, output_path)
    app_path = os.path.join(output_path, 'RetroFE.app')
    if not os.path.exists(app_path):
      copytree(os_path, output_path)
    shutil.copy(src_exe, output_path + '/RetroFE.app/Contents/MacOS/')





