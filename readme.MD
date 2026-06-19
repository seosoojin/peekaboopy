# PeekABoo signal image reconstruction API (Python version)

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/license-private-lightgrey)

High-performance reconstruction API using Python, Cython/ctypes, and Intel MKL / OpenBLAS backends.

The system solves large-scale linear reconstruction problems (CGNR) using numpy optmized BLAS solvers orchestrated by a Python worker pool and FastAPI layer.

---

## 📚 Index

1. [Features](#features)
2. [Architecture](#architecture)
3. [Design](#design)
4. [Run Command](#run-command)
5. [Environment Variables](#environment-variables)
6. [Clean Architecture](#clean-architecture)

---

## 🚀 Features

- CGNR solver
- Worker pool with bounded concurrency (threading / queue)
- REST API using FastAPI
- Dynamic scheduler (CPU + memory + queue)
- PNG reconstruction output

---
## Execution model
- Requests become jobs
- Jobs are queued
- Workers execute jobs asynchronously
- BLAS handles heavy numerical computation