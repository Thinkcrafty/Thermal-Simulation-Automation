# Thermal Simulation Automation

Automate the generation of 3D polyhedral meshes from STEP CAD geometry using **Python and ANSYS Fluent Meshing**.

This repository uses a Python script to batch-process STEP files and a Fluent journal file to execute a repeatable **Watertight Geometry** meshing workflow.

## Overview

The automation separates orchestration from meshing:

- **Python (`runner.py`)** discovers STEP files, prepares the journal input, launches Fluent in batch mode, and records the run output.
- **Fluent journal (`clean.jou`)** imports the CAD geometry, generates a surface mesh, updates the geometry regions, creates a polyhedral volume mesh, and writes the mesh file.

### Workflow

```text
INPUT_CAD/*.STEP
      |
      v
runner.py
  - discover STEP files
  - substitute geometry/output paths
  - launch Fluent in meshing mode
      |
      v
clean.jou
  - initialize Watertight Geometry
  - import STEP geometry
  - generate surface mesh
  - describe geometry and update regions
  - generate polyhedral volume mesh
  - write mesh
      |
      v
meshes/*.msh
```

## Repository structure

```text
Thermal-Simulation-Automation/
├── INPUT_CAD/       # Place STEP geometry files here
├── meshes/          # Generated mesh files (created by runner.py)
├── clean.jou        # Fluent Meshing journal template
├── runner.py        # Python batch automation script
├── log_final.txt    # Example Fluent execution transcript
└── README.md
```

## Requirements

- Windows
- ANSYS Fluent with Fluent Meshing (workflow tested with **ANSYS Fluent 2024 R1**)
- Python 3.x
- A valid ANSYS license and a working Fluent installation
- STEP (`.step` or `.stp` is not currently selected by the original runner; use `.step`) CAD input files

The current `runner.py` contains a machine-specific Fluent executable path. Update `fluent_exe` to match your ANSYS installation before running.

## How it works

### 1. Batch orchestration in Python

The runner:

1. Creates the output directory if it does not exist.
2. Reads `clean.jou` as a journal template.
3. Iterates through STEP files in `INPUT_CAD/`.
4. Replaces the `%GEOM%` and `%OUT%` placeholders with absolute paths.
5. Writes the populated journal to `temp.jou`.
6. Starts Fluent using `subprocess.Popen`.
7. Waits for Fluent to finish before moving to the next file.

The Fluent process is started with these arguments:

| Argument | Purpose |
|---|---|
| `3ddp` | 3D double-precision mode |
| `-meshing` | Starts Fluent in meshing mode |
| `-t4` | Uses four Fluent compute processes |
| `-g` | Runs without the graphical interface |
| `-i temp.jou` | Executes the generated journal file |

### 2. Meshing workflow in Fluent

The journal uses Fluent's workflow API through `%py-exec` commands.

| Stage | Operation |
|---|---|
| Initialization | Initializes the Watertight Geometry workflow |
| Geometry import | Imports the STEP file with length units set to metres |
| Local sizing | Adds the local sizing task |
| Surface meshing | Generates the surface mesh |
| Geometry description | Sets the geometry as conformal, with fluid regions and no voids |
| Boundary update | Updates boundary conditions |
| Region update | Updates the regions |
| Volume meshing | Generates a polyhedral volume mesh |
| Export | Writes the mesh to the output path |
| Exit | Closes Fluent |

The volume fill is explicitly set to `polyhedra`.

## Usage

1. Clone the repository:

   ```bash
   git clone https://github.com/Thinkcrafty/Thermal-Simulation-Automation.git
   cd Thermal-Simulation-Automation
   ```

2. Open `runner.py` and update the Fluent executable path if required:

   ```python
   fluent_exe = r"C:\\Program Files\\ANSYS Inc\\v241\\fluent\\ntbin\\win64\\fluent.exe"
   ```

3. Place your STEP CAD files in `INPUT_CAD/`.

4. Run the automation:

   ```bash
   python runner.py
   ```

5. The generated mesh files are written to `meshes/`. Review the Fluent output log to verify that each run completed successfully.

## Example execution

The committed `log_final.txt` records a successful run with ANSYS Fluent 2024 R1 on **4 April 2026**.

| Metric | Recorded result |
|---|---:|
| Surface faces | 7,250 |
| Maximum surface skewness | 0.3407 |
| Volume cells | 10,809 |
| Minimum orthogonal quality | 0.4370 |
| Cells with orthogonal quality below 0.05 | 0 |
| Total Fluent transcript duration | Approximately 37 seconds |

These values describe the geometry and settings in the supplied example log. They are not guaranteed for other CAD models or meshing settings.

## Notes and limitations

- The current script uses a hard-coded Windows Fluent installation path.
- The current runner searches for files ending in `.step` (case-insensitive).
- The current output naming logic is based on replacing the lowercase `.step` suffix. For uppercase extensions such as `.STEP`, inspect the resulting name or normalize the extension before using the output.
- The current script writes every run to `log_final.txt`; in a multi-file batch, later runs overwrite earlier logs.
- `process.wait()` waits for Fluent to exit, but the original script does not check the process return code or independently verify that a valid mesh was written.
- The journal assumes the supplied geometry is suitable for the selected Watertight Geometry setup. Complex CAD models may require enclosure creation, leak treatment, boundary-layer controls, or different region settings.
- A successful mesh-generation run does not by itself establish mesh independence or solution accuracy. Inspect mesh quality and perform refinement studies appropriate to the simulation.

## License

No license file is currently included. Add a license before redistributing or reusing this project under explicit terms.
