import json
import os
import shutil
import subprocess
import csv

MAYA_BATCH = r"C:\Program Files\Autodesk\Maya2023\bin\mayabatch.exe"
SCRIPT = r'process_data.py'
DB = r'p:\AAA_Motion\db\AAA_repo.json'
ROOT = r'P:/AAA_Motion'
TAG = 'SLV'
TYPE = 'fbx'
ARCHIVE_ROOT = os.path.join(ROOT, 'ARCHIVE').replace('\\', '/')
CSV_NAME = 'AAA_Repository_breakdown.csv'

def collect_and_process_fbx(root: str, tag: str= 'SLV', filetype: str= 'fbx', archive_root: str= 'ARCHIVE'):
    file_count = 0
    all_files = []
    arc_files = []
    if not root:
        return
    if not os.path.exists(archive_root):
        os.makedirs(archive_root, exist_ok=True)
    if os.path.exists(root):
        print(f'ROOT: {root}')
        walk = os.walk(root)
        for r, d, f in walk:
            if tag.lower() in r.lower():
                for _f in f:
                    if tag.lower() in _f.lower() and _f.lower().endswith(filetype.lower()):
                        if _f not in all_files:
                            file_count += 1
                            append_path = os.path.join(r, _f).replace('\\', '/')
                            print(f'APPEND PATH: {append_path}')
                            all_files.append(append_path)
                        else:
                            print(f'DUPLICATE DETECTED: {_f}')
                            # MOVE DUPLICATE TO ARCHIVE
                            full_path = os.path.join(r, _f).replace('\\', '/')
                            if archive_root in full_path:
                                print(f'FILE APREADY IN ARCHIVE: {full_path}.  Skipping...')
                                continue
                            arch_path = full_path.replace(root, archive_root)
                            arch_path = arch_path.replace('\\', '/')
                            print(f'ARC PATH added to arc_files: {arch_path}')
                            arc_files.append(arch_path)
                            if not os.path.exists(os.path.dirname(arch_path)):
                                print(f'Path not found.  Creating {os.path.dirname(arch_path)}...')
                                os.makedirs(os.path.dirname(arch_path), exist_ok=True)
                            if not os.path.exists(arch_path):
                                print(f'FIle not found in archive.  Moving {full_path} to {arch_path}')
                                shutil.move(full_path, arch_path)
    print(f'Total Files: {file_count}')
    print(f'Archived Files: {len(arc_files)}')
    if len(arc_files) > 0:
        return all_files, archive_root
    return all_files, None

def run_maya_process(filename):
    cmd = (
        f"python(\"import sys; sys.path.append(r'{os.path.dirname(SCRIPT)}'); "
        f"import process_data; process_data.main()\")"
    )
    args = [
        MAYA_BATCH,
        "-batch",
        "-command", cmd,
        filename,
        DB
    ]
    print(f'running args: {args}')
    try:
        subprocess.run(args, check=True)
        return 'Success'
    except Exception as e:
        return e

def archive_files(archive_path: str):
    if archive_path:
        shutil.make_archive(archive_path, 'gztar', ROOT)

def convert_json_to_csv(jfile, cfile):
    try:
        data = json.load(open(jfile))

        rows = []
        for k, v in data.items():
            v = dict(v)       # copy
            v["file"] = k     # move the key into the row
            rows.append(v)

        with open(cfile, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)
        return True
    except Exception:
        return False

def main():
    files, arc_path = collect_and_process_fbx(root=ROOT, tag=TAG, filetype=TYPE, archive_root=ARCHIVE_ROOT)
    if files:
        for f in files:
            try:
                success = run_maya_process(f)
                print(success)
            except Exception as e:
                print(f'FAILURE: {e}')
                continue

    # Convert data to CSV
    csv_path = os.path.join(ROOT, 'csv')
    if not os.path.exists(csv_path):
        os.makedirs(csv_path)
    csv_file = os.path.join(csv_path, CSV_NAME)
    csv_success = convert_json_to_csv(DB, csv_file)
    if csv_success:
        print(f'{CSV_NAME} has been created!')
    else:
        print('CSV may have failed.  Womp womp.')

    if arc_path:
        archive_files(arc_path)


if __name__ == '__main__':
    main()