# Case study retest: Snowdon Towers in Revit 2026

A public case study ([meet-rehman/revit-mcp-case-study](https://github.com/meet-rehman/revit-mcp-case-study)) tested an older, different server, "Autodesk-Revit-MCP-Server", on the Snowdon Towers sample. Four things failed there. This page repeats those checks with AEC Model Bridge.

Setup: server and add-in 1.6.4 (test D repeated with a 1.6.5 build), Revit 2026 build 26.0.10.8, document "Snowdon Architectural - Copy" (a copy of the Autodesk sample, opened without its linked models and never saved). The model has 1,128 walls, the same number as in the case study. The hardware differs from the case study, so compare the outcome, not the seconds.

| Test | Result | Measured in live Revit |
|---|---|---|
| A. Check the material of all walls | PASS | 1,128 of 1,128 walls in each of three ways, see below. Revit stayed usable. |
| B. Open the Level 1 plan | PASS | Opened on the first try, 0.46 s. |
| C. Create a 3D section | UNTESTED | Not run: the test session had no approval step available. |
| D. Doors on Level 1 | FAIL in 1.6.4, PASS in 1.6.5 | 35 doors with exact level names in both. With a level name that does not exist, 1.6.4 returned all 142 doors and 1.6.5 refuses the call. |

The health check answered after every test.

## A. Wall materials

| Way | Time | Walls |
|---|---|---|
| Read tools: three pages of `revit_get_elements_by_type`, then `revit_calculate_material_quantities` | 0.13 s and 0.6 s | 1,128 |
| `revit_run_job` with `mode="read"`, then `revit_job_status` | 0.49 s | 1,128 |
| One `revit_execute_python` call with `mode="read"` | 0.51 s | 1,128 |

The script found a material on 1,086 walls and none on 42, and 23 different materials. The first job run could not be read back, because the test client had closed its server session. A job belongs to the server process that started it. The second run, in one session, passed.

Two pages of 500 walls were cut to about 400 rows by the response size limit. The reply says so and gives a cursor for the rest.

## B. Level 1 plan

There is no separate tool to open a view. The test used a short read-mode script with `uidoc.RequestViewChange`. The next `revit_get_context` reported the floor plan "L1" as the active view.

## D. Level filter

The model has no level called "L1". It has three: "L1 - Block 35" (8 doors), "L1 - Block 37" (17) and "L1 - Block 43" (10), together 35.

`revit_get_elements_by_type` with `level: "L1"` returned all 142 doors without a warning, because an unknown level name switched the filter off. `revit_batch_set_parameters_by_filter` used the same code, so a wrong level name would have changed the whole category (found in the code, not run on a model).

Since 1.6.5 both tools refuse an unknown level name and list the levels of the model. The batch tool also refuses an empty filter and an unknown filter key. Checked in live Revit for `revit_get_elements_by_type`. The refusal in the batch tool has unit tests only and is UNVERIFIED in live Revit.

## Also seen

Revit showed an "Unresolved References" dialog while the model opened, and every request stayed queued until a person closed it. Version 1.6.4 did not name the dialog. Version 1.6.5 does (issue #371); that part is UNVERIFIED in live Revit.
