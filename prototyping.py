import os
import shutil
import subprocess

MAYA_BATCH = r"C:\Program Files\Autodesk\Maya2023\bin\mayabatch.exe"

def testing_shit(root: str, tag: str='SLV', filetype: str='fbx', archive_root: str='ARCHIVE'):
    file_count = 0
    all_files = []
    arc_files = []
    if not root:
        return
    if not os.path.exists(archive_root):
        os.makedirs(archive_root, exist_ok=True)
    if os.path.exists(root):
        walk = os.walk(root)
        for r, d, f in walk:
            if tag.lower() in r.lower():
                for _f in f:
                    if tag.lower() in _f.lower() and _f.lower().endswith(filetype):
                        if _f not in all_files:
                            file_count += 1
                            all_files.append(_f)
                        else:
                            # MOVE DUPLICATE TO ARCHIVE
                            full_path = os.path.join(r, _f)
                            full_path = full_path.replace('\\', '/')
                            arch_path = full_path.replace(root, archive_root)
                            arch_path = arch_path.replace('\\', '/')
                            arc_files.append(arch_path)
                            # shutil.copy2(full_path, arch_path)
                            if not os.path.exists(os.path.dirname(arch_path)):
                                os.makedirs(os.path.dirname(arch_path), exist_ok=True)
                            shutil.copy2(full_path, arch_path)
    print(f'Total Files: {file_count}')
    if len(arc_files) > 0:
        shutil.make_archive(archive_root, 'gztar', root)

testing_shit(root="P:/AAA_Motion", tag='SLV', filetype='fbx', archive_root='P:/AAA_Motion/ARCHIVE')

