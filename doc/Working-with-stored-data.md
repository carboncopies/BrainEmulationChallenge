# Working with stored data: a guide for script writers

Everything NES makes for you is stored on the server: Netmorph outputs, saved
simulations, models, renders and Neuroglancer datasets. Since NES 1.9.0, each
stored item also carries a small **metadata** file that says who made it, with
what, how it ended, what it came from, and whether it must be kept. Your
script can add its own information to it, such as the batch, the sample and
the results.

This guide shows how to use that from a script. You need:

- PythonClient 1.5.1 or later, as pinned by an up-to-date BrainEmulationChallenge.
  Update with `git pull` and `git submodule update --init PythonClient`.
- A server running NES 1.9.1 or later. PythonClient 1.5 refuses to work with
  an NES older than 1.9.

The full reference, with every field and route, is
[`Docs/Metadata.md` in BrainGenix-NES](https://gitlab.braingenix.org/carboncopies/BrainGenix-NES/-/blob/master/Docs/Metadata.md).

## 1. Logging in

Scripts log in with your own BrainGenix account. Set it up once per machine,
as described in the [README](../README.md#logging-in-to-the-braingenix-api)
and in `PythonClient/Docs/LoggingIn.md`. After that, every script logs in by
itself.

## 2. Who owns what

- Everything a script makes is stored under **your** username, in your own
  folder on the server: `/var/lib/BrainGenix/NES/<you>/`.
- **Everyone can read everything:** list it, read its metadata, fetch its
  files, load a colleague's save or model.
- **Only the owner or an admin can change something:** its metadata fields
  and its do-not-delete mark.
- Older shared data from before December 2026 is under the account
  `Admonishing`.

## 3. The kinds of stored items, and their IDs

| Kind | What it is | Its ID | How your script gets the ID |
| --- | --- | --- | --- |
| `NetmorphOutput` | the folder of files from one Netmorph run | a UUID | `MySim.NetmorphOutputID` after `Netmorph_Start` or `Netmorph_RunAndWait` |
| `SavedSimulation` | a saved simulation (`.NES` file) | its save name, with timestamp | the return value of `SaveSimulation` / `BGNES_save` |
| `Model` | a neuronal circuit model from `ModelSave` | the name you gave it | your own name |
| `Renders` | the EM or calcium images of one simulation | the simulation's UUID | `MySim.SimulationUUID`, known from the moment the simulation is created |
| `NeuroglancerDataset` | a dataset made for Neuroglancer | a UUID | `EM.GetDatasetHandle()` |

**Every simulation has a permanent ID, its `SimulationUUID`.** The old
`SimulationID` numbers start again at 0 whenever NES restarts, so don't use
them to find data later. A simulation loaded from a save gets a new UUID.

**Models or saves?** Both keep a network for later use, in different ways:

- **A model** (`MySim.ModelSave(name)`, later `MySim.ModelLoad(name)` into a
  new simulation) stores the network itself: neurons, compartments, receptors
  and their strengths. Loading it is quick. **Use models for networks grown
  with Netmorph,** and for SC and LIFC networks in general.
- **A save** (`SaveSimulation`, `bg_api.BGNES_save()`) stores the list of
  requests that built the simulation, and loading it runs all of them again.
  For a Netmorph network that means growing it again, which takes long and
  makes a new Netmorph output. **Use saves for ball-and-stick (BS) networks,**
  which a script builds with a modest number of requests and which a model
  cannot store.

## 4. What NES records by itself

You don't have to do anything for this. For every item, NES writes:

- **who and when:** owner, who made it, created and finished times;
- **how it ended:** `Running`, `Done` or `Failed`, and the run time;
- **with what:** NES and Netmorph versions, and for a Netmorph run the model
  text (kept as `model.netmorph` in the output folder), its checksum, the
  random seed and the regions with their neuron counts;
- **the files:** names, sizes and checksums;
- **links:** what it came from. A save or model links to its simulation and
  its Netmorph output; a simulation loaded from a save or model links back to
  it; renders and Neuroglancer datasets link to their simulation and Netmorph
  output.

PythonClient adds the **client** part: your script's path and arguments, its
git commit and whether it had uncommitted changes, the PythonClient version,
the machine and your OS user. Values of arguments that look like passwords,
tokens or keys are replaced by `***`. To leave the client part out, set the
environment variable `BRAINGENIX_NO_CLIENT_CONTEXT=1`.

## 5. Adding your own information

Pass `metadata={...}` when you make the item. These fields go into the item's
`user` section:

```python
info = {"batch": "mb-phase1", "sample": 17, "tags": ["phase1", "mushroom-body"],
        "description": "KC radius 600, dm weight 0.2"}

RunResponse = MySim.Netmorph_RunAndWait(modelcontent, _NeuronClass='LIFC', metadata=info)
output_id = MySim.NetmorphOutputID          # keep this to find the output later
sim_uuid = MySim.SimulationUUID

MySim.ModelSave(Args.modelname, metadata=info)
```

A save takes the same argument: `ClientInstance.SaveSimulation(MySim, metadata=info)`,
or `bg_api.BGNES_save(metadata=info)` in a ball-and-stick script.

Results you compute later can be added afterwards, to an item you own:

```python
ClientInstance.Storage_SetMetadata("NetmorphOutput", output_id,
                                   usable_PNKC=683, drivable_PNKC=38)
ClientInstance.Storage_SetMetadata("NetmorphOutput", output_id, remove=["description"])
```

Good fields to use:

| Field | Use |
| --- | --- |
| `batch` | the name of the batch or experiment, the same for all its samples |
| `sample` | the sample number within the batch |
| `tags` | a list of words to find items by (must be a list of strings) |
| `description` | one line a person can read |
| results | your scores, e.g. `usable_conns2`, under names of your choice |
| `cell_types` | the cell type of each region or neuron (see below) |

Keep it small: the whole `user` section may be at most 64 KB. Put data in
files and results and labels in metadata.

**Cell types.** Netmorph only knows its growth templates (pyramidal,
interneuron). The types you mean (for example PN, KC, MBON, APL in the
mushroom body) go into `cell_types`, by region or by neuron:

```python
info["cell_types"] = {"by": "region", "map": {"PN": "PN", "KC": "KC", "MBON": "MBON", "APL": "APL"}}
```

When your regions are already named after the types, let NES fill this in:
`Netmorph_RunAndWait(..., cell_types_from_regions=True)`. A model saved from
the simulation keeps the map. The realism tester (BrainEmulationChallenge
1.7.0) uses it for Netmorph outputs, so you no longer need its `--cell-types`
or `--types-from region` options there. For saved NES models it will once it
can read the current model file format.

## 6. Finding stored data

`Storage_List` lists items, filtered as you like. Each item comes with its
kind, ID, owner, times, outcome, size, do-not-delete mark, tags, links, and
the batch, sample and description if set.

```python
mine   = ClientInstance.Storage_List("NetmorphOutput", owner="<you>")
phase1 = ClientInstance.Storage_List("NetmorphOutput", tag="phase1")
kept   = ClientInstance.Storage_List(do_not_delete=True)
family = ClientInstance.Storage_List(simulation=sim_uuid)   # everything one simulation made

meta = ClientInstance.Storage_GetMetadata("NetmorphOutput", output_id)
print(meta["nes"]["outcome"], meta["user"].get("usable_conns2"))
```

In BG_API scripts the same calls are `bg_api.BGNES_list_stored(...)`,
`bg_api.BGNES_get_metadata(...)`, `bg_api.BGNES_set_metadata(...)` and so on
(after you have created or loaded a simulation).

## 7. Fetching what you found

- **Netmorph output files:**

  ```python
  files = ClientInstance.Netmorph_ListOutputFiles(output_id)
  data = ClientInstance.Netmorph_GetOutputFile(output_id, "202612161335_net.txt.neurons.zst")
  ```

  Large files of finished runs may be compressed (`<name>.zst`); read them
  with `zstd -dc`. On the VM you can also read the folder directly, at
  `/var/lib/BrainGenix/NES/<owner>/NetmorphOutput/<output_id>/`, **but please
  don't change anything there.**
- **A save or a model,** yours or a colleague's: load it by name, as before
  (`Simulation/Load`, `bg_api.BGNES_load(save_name)`, `MySim.ModelLoad(name)`).
  NES looks in your own folder first, then in everyone's.
- **A Neuroglancer dataset,** any time, also long after its simulation is
  gone and after NES restarts:

  ```python
  url = ClientInstance.Storage_GetNeuroglancerURL(dataset_id)
  ```
- **Render images** are now kept per simulation, in `Renders/<SimulationUUID>/`
  instead of `Renders/Simulation<N>/`. `SaveImageStack` still saves them under
  the old local names (`Simulation<N>_Region…`), so scripts that read them
  need no change.

## 8. Keeping results: the do-not-delete mark

Disk space runs out, and old outputs get cleaned up. Mark the items your
results depend on, so that they are kept:

```python
ClientInstance.Storage_SetDoNotDelete("NetmorphOutput", output_id, True,
                                      reason="samples behind the Phase 1 results")
ClientInstance.Storage_SetDoNotDelete("NetmorphOutput", output_id, False)   # clear it again
```

- NES never deletes stored data by itself. The mark is a promise that
  clean-up tools keep: they skip marked items and report them as kept.
- Only the owner or an admin can set or clear a mark. Every change is
  recorded with who, when and why.
- The 700 mushroom-body and 700 Phase 0 outputs behind our optimization
  results are already marked.
- A good habit: at the end of a batch, mark the outputs your results
  spreadsheet refers to.

## 9. An example: from a batch to a shared result

This made-up example shows where in a script each of these calls is useful.
Two scripts: one grows and scores a batch of networks, the other, run later,
perhaps by someone else, makes EM data from the best one. `model_text()` and
`count_usable_connections()` stand for your own code.

**The batch script.** Connect, then for each sample: grow, score, save.

```python
import BrainGenix.NES as NES

ClientCfg = NES.Client.Configuration()
ClientCfg.Mode = NES.Client.Modes.Remote
ClientCfg.Host, ClientCfg.Port, ClientCfg.UseHTTPS = "localhost", 8000, False
ClientCfg.AuthenticationMethod = NES.Client.Authentication.Password   # uses your saved login
Client = NES.Client.Client(ClientCfg)

BATCH = "mb-radius-scan"
for sample, radius in enumerate([400, 500, 600]):
    SimCfg = NES.Simulation.Configuration()
    SimCfg.Name, SimCfg.Seed = f"{BATCH}-{sample}", sample
    MySim = Client.CreateSimulation(SimCfg)

    # 1. Grow the network, and say what this run is. The batch, sample, tags and
    #    parameters go into the metadata of the Netmorph output; the region
    #    names (PN, KC, MBON, ...) become its cell types.
    info = {"batch": BATCH, "sample": sample, "tags": ["radius-scan"],
            "parameters": {"KC.shape.radius": radius}}
    result = MySim.Netmorph_RunAndWait(model_text(radius), _NeuronClass="LIFC",
                                       metadata=info, cell_types_from_regions=True)
    if not result["Success"]:
        continue        # NES has already recorded that this run failed, and when

    # 2. Score it, and add the score to the same Netmorph output.
    score = count_usable_connections(MySim)
    Client.Storage_SetMetadata("NetmorphOutput", MySim.NetmorphOutputID, usable_PNKC=score)

    # 3. Keep the grown network as a model, so that it never has to be grown
    #    again. NES links the model to its Netmorph output, and the model keeps
    #    the cell types.
    MySim.ModelSave(f"{BATCH}-{sample}", metadata=dict(info, usable_PNKC=score))
```

**At the end of the batch:** find the best model, and mark it and the
Netmorph output it came from, so that clean-ups keep them.

```python
models = Client.Storage_List("Model", tag="radius-scan")
best = max(models, key=lambda m: Client.Storage_GetMetadata("Model", m["ID"])["user"]["usable_PNKC"])
Client.Storage_SetDoNotDelete("Model", best["ID"], True, reason="best of the radius scan")
Client.Storage_SetDoNotDelete("NetmorphOutput", best["Links"]["netmorph_output"], True,
                              reason="grown network of the best radius-scan model")
```

**The acquisition script,** another day. It loads the model into a new
simulation instead of growing the network again.

```python
MySim = Client.CreateSimulation(SimCfg)        # a new simulation, with its own SimulationUUID
MySim.ModelLoad("mb-radius-scan-2")            # NES records that it came from this model

EM = MySim.AddVSDAEM(EMConfig)                 # set up and render as usual
EM.DefineScanRegion(...)
EM.QueueRenderOperation(); EM.WaitForRender()
EM.PrepareNeuroglancerDataset(); EM.WaitForConversion()

# 4. Describe the dataset, and print a link to it.
dataset = EM.GetDatasetHandle()
Client.Storage_SetMetadata("NeuroglancerDataset", dataset, tags=["radius-scan"],
                           description="EM of the best radius-scan model")
print(Client.Storage_GetNeuroglancerURL(dataset))
```

**Later, anyone** can see what the batch made, follow the links, and open the
data, without the scripts' local files:

```python
for item in Client.Storage_List(tag="radius-scan"):
    print(item["Kind"], item["ID"], item["Owner"], item["DoNotDelete"], item["Links"])

everything = Client.Storage_List(simulation=MySim.SimulationUUID)    # all one simulation made
url = Client.Storage_GetNeuroglancerURL(dataset)                     # also after NES restarts
```

## 10. ExpsDB files and metadata

Our batch scripts keep ExpsDB JSON files of what they ran. They can go on
doing that, but the metadata is the better place for what came from what,
because it travels with the data and everyone can read it through the API. Pass
the batch, sample, parameters and results with `metadata=`, and both stay in
step. The BrainGenix Manager will use the metadata to show stored experiments
as a tree of what was made from what.

## 11. Quick reference

| To | PythonClient (`ClientInstance` = `NES.Client.Client`) | BG_API |
| --- | --- | --- |
| add fields when making an item | `metadata=` on `Netmorph_Start`, `Netmorph_RunAndWait`, `ModelSave`, `SaveSimulation` | `BGNES_save(metadata=...)` |
| types from region names | `cell_types_from_regions=True` on `Netmorph_Start` / `Netmorph_RunAndWait` | |
| list stored items | `Storage_List(kind, owner, do_not_delete, tag, simulation)` | `BGNES_list_stored(...)` |
| read an item's metadata | `Storage_GetMetadata(kind, id)` | `BGNES_get_metadata(...)` |
| change or remove your fields | `Storage_SetMetadata(kind, id, remove=[...], **fields)` | `BGNES_set_metadata(...)` |
| keep an item | `Storage_SetDoNotDelete(kind, id, value, reason)` | `BGNES_set_do_not_delete(...)` |
| open a stored dataset | `Storage_GetNeuroglancerURL(id)` | `BGNES_get_neuroglancer_url(id)` |
| Netmorph output files | `Netmorph_ListOutputs(owner)`, `Netmorph_ListOutputFiles(id)`, `Netmorph_GetOutputFile(id, name)` | |

A request NES refuses (a malformed field, or changing someone else's item)
raises a `RuntimeError` that says why.
