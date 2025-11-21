# AAA FBX Parser
This utility is intended to go through Rouge Studios' AAA Motion Library and collect data from FBX files for use in identifying information about those file in a consistent way.
## Features
Currently, utilizes 2 python files.  The first file _FBX_Data_Parser.py_ handles the task of going through the folder structure and collecting the necessary data.  It also looks for duplicate files and begins the planning stage for both ignoring those and then moving them to an archive.  The second file, _process_data.py_ is a script intended to be used by the command line parser at runtime.

- *FBX_Data_Parser.py*:
  - main(): activates _collect_andprocess_fbx()_ function with in formation set in the variables up top.
  - collect_and_process_fbx(): This process goes through the folder structure and identifies FBX files and duplicates and saves them into one of two lists.  Files that are saved in all_files get processed.  If a file already exists in all_files it gets saved in arc_files for later archival.
  - run_maya_process(): This is the function that parses through the files in all_files and runs the process_data.py script that runs in a mayabatch.exe subprocess.
  - archive_files(): Creates a .tar file of any duplicated files
  - convert_json_to_csv(): This is the function that creates the CSV File
- *process_data.py*:
  - Only runs one command, _process_file()_.  This is a Maya script that does the following:
    - checks to make sure that the json database exists
    - imports the json database
    - opens the file to be processed.
    - collects, FPS, start time, end time, then calculates total time and seconds
    - Looks for root objects of the type "locator" and then counts them as "Characters"
    - Saves the information to the database and closes the file.

## Future
- A User Interface could be designed to put the data being processed into user changable variables, instead of script header variables.
- Some variables could be saved into a YML or CFG config file

