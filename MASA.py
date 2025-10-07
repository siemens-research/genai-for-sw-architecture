# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

from preprocessing.preprocessing_wrapper import PreprocessingWrapper
from deptree.deptree_wrapper import DepTreeWrapper


import sys
from pathlib import Path
import json
import os

if __name__ =="__main__":

    if len(sys.argv) < 2:
        print("Usage: python3 MASA.py <notebook path> <output folder path>")
        sys.exit(1)

    nb_path = str(sys.argv[1])  # first argument after script name
    output_folder = str(sys.argv[2])

    with open("config.json", "r") as f:
        config = json.load(f)
    config["nb_path"] =  str(nb_path)
    config["output_folder"] =  str(Path(output_folder))
    with open("config.json", "w") as f:
        json.dump(config, f, indent=4)    
        f.flush()
        os.fsync(f.fileno()) 

    out_folder = Path(output_folder+"/code")

    out_folder.mkdir(parents=True, exist_ok=True)

    preprocessor = PreprocessingWrapper(nb_path=nb_path)
    cells_list = preprocessor.wrap_preprocessing()
    deptreewrapper = DepTreeWrapper(cells_list)
    deptree = deptreewrapper.wrap_deptree()
    new_deptree = []
    for cell in deptree:
        new_deptree.append(cell.to_dict())

    config = {"recursion_limit": len(new_deptree)*10}
    from agents.MASA_wrapper import graph

    final_results=graph.invoke(input={"deptree": new_deptree,"output_folder":output_folder},config=config)
    print(final_results["system_output"][0].content)