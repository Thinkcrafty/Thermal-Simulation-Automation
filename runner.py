import os
import subprocess

fluent_exe = r"C:\Program Files\ANSYS Inc\v241\fluent\ntbin\win64\fluent.exe"

input_folder = "INPUT_CAD"
output_folder = "meshes"
num_cores = 4

os.makedirs(output_folder, exist_ok=True)

with open("clean.jou", "r") as f:
    template = f.read()

for file in os.listdir(input_folder):
    if file.lower().endswith(".step"):

        step_path = os.path.abspath(os.path.join(input_folder, file))
        msh_path = os.path.abspath(os.path.join(output_folder, file.replace(".step", ".msh")))

        print(f"\nProcessing: {file}")

        jou_content = template.replace("%GEOM%", step_path).replace("%OUT%", msh_path)

        with open("temp.jou", "w") as f:
            f.write(jou_content)

        log_file = f"log_final.txt"

        with open(log_file, "w") as log:
            process = subprocess.Popen([
                fluent_exe,
                "3ddp",
                "-meshing",
                f"-t{num_cores}",
                "-g",
                "-i", "temp.jou"
            ], stdout=log, stderr=subprocess.STDOUT)

            process.wait()

        print(f"Finished: {file}")
        print(f"Log: {log_file}")

print("\nAll done.")