# MASA: Multi-Agent System for Software Architecture

MASA (Multi-Agent Software Architecture) is a generative AI-powered framework that transforms exploratory Jupyter notebooks into production-ready, modular software architectures. It leverages a pipeline of LLM-based agents—each specialized in tasks like architectural planning, code refactoring, and directory structuring—to address the reproducibility, maintainability, and scalability issues of notebook-based workflows.

## 🧠 Motivation

Jupyter notebooks are widely used in data science and machine learning for rapid prototyping. However, as projects grow, these notebooks often become:

- Monolithic and hard to scale
- Fragile due to hidden dependencies
- Difficult to maintain or integrate into CI/CD pipelines

MASA tackles these issues by introducing **structured reasoning** and **agent specialization**, grounded in principles like **DRY** and **SOLID**.

---

## 🧱 System Architecture

MASA is composed of the following stages:

1. **Notebook Parsing & Cleaning**
   - Parses `.ipynb` files using `nbformat`
   - Extracts and cleans code cells, separating out inline comments

2. **Code Dependency Analysis**
   - Builds a directed acyclic graph (DAG) of code cells
   - Uses AST parsing to detect variable, function, and import dependencies

3. **Multi-Agent Refactoring Framework**
   - **Architect Agent**: Produces Architecture Design Records (ADRs) to guide modularization
   - **Developer Agent**: Refactors code into modular units following ADRs
   - **Structure Agent**: Generates a file system layout based on the refactored code

4. **Output Generation**
   - Produces a structured, maintainable codebase organized into modules and folders

---

## 🚀 How to Run

###  Run the MASA script with the required arguments
   - `python3 MASA.py "<path_to_notebook>" "<output_path>"`

---

## 📦 Key Components

- `notebook_parser.py`: Extracts and cleans notebook content
- `dependency_builder.py`: Constructs the dependency tree
- `architect_agent.py`: Designs modular structure (ADRs)
- `developer_agent.py`: Applies refactoring to code
- `structure_agent.py`: Organizes code into files and folders

---


## 📚 Based On

This project is part of the master’s thesis:

> **"Leveraging Generative AI for Software Architecture"**  
> Technische Universität München  
> Author: Youssef Lotfy

---

Contact:

> Hanya Elhashemy, hanya.elhashemy@siemens.com
> Steffen Klepke, steffen.klepke@siemens.com

---