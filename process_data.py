from maya import cmds
import json
import os
import sys

# -----------------------------------------------------------
# Parse arguments when called from mayabatch
# -----------------------------------------------------------
def main():
    """
    This gets executed when Maya calls:
    python("import process_mocap; process_mocap.main()")
    """

    # Maya passes arguments via sys.argv AFTER the Maya launch args.
    # We expect: sys.argv[-2] = filename, sys.argv[-1] = db
    if len(sys.argv) < 3:
        print("ERROR: No args passed. Usage: mayabatch -command \"python(\\\"import process_mocap; process_mocap.main()\\\") file db\"")
        return

    filename = sys.argv[-2]
    db       = sys.argv[-1]

    process_file(filename, db)


# -----------------------------------------------------------
# Your existing function (slightly cleaned)
# -----------------------------------------------------------
def process_file(filename=None, db=None):

    # Ensure DB exists
    if not os.path.exists(db):
        os.makedirs(os.path.dirname(db), exist_ok=True)
        with open(db, 'w') as save:
            json.dump({}, save, indent=4)

    # Load DB
    with open(db, 'r') as d:
        jdb = json.load(d)

    # Process the file
    cmds.file(filename, o=True, f=True)

    fps = cmds.currentUnit(q=True, time=True)
    fps_list = {
        "game": 15,
        "film": 24,
        "pal": 25,
        "ntsc": 30,
        "show": 48,
        "palf": 50,
        "ntscf": 60
    }
    if 'fps' in fps:
        fps = float(str(fps).strip('fps'))
    elif fps in fps_list.keys():
        fps = float(fps_list.get(fps))
    else:
        fps = None

    start_time = cmds.playbackOptions(q=True, minTime=True)
    end_time = cmds.playbackOptions(q=True, maxTime=True)

    total_time = float(end_time) - float(start_time)
    fps_val = fps
    seconds = total_time / fps_val if fps_val else None

    characters = []
    objects = cmds.ls(type="transform")
    processed = False

    for obj in objects:
        parents = cmds.listRelatives(obj, ap=True)
        if not parents:
            children = cmds.listRelatives(obj, c=True) or []
            for child in children:
                try:
                    if cmds.objectType(child) == 'locator':
                        characters.append(obj)
                except Exception:
                    pass
    if len(characters) > 0 and fps and start_time and end_time and total_time and seconds:
        processed = True
    # Store in DB
    jdb[filename] = {
        "count": len(characters),
        "chars": characters,
        "fps": fps,
        "start": start_time,
        "end": end_time,
        "frames": total_time,
        "seconds": seconds,
        "processed": processed
    }

    with open(db, 'w') as d:
        json.dump(jdb, d, indent=4)

    cmds.file(new=True, f=True)


# If launched directly
# if __name__ == "__main__":
#     main()
