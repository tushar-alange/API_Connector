Code might execute for long time in-case of pagination so add constraint or limit for pagiation related OUTPUTS

# Simple API Connector

A minimal connector that pulls data from a paginated REST API and saves it to a file.

## Features
- GET requests with **retries and exponential backoff** (network errors, 429, 5xx)
- **Page-based pagination**: stops when a page comes back empty
- **Checkpointing**: saves the last completed page, so a crashed run resumes where it stopped
- **Output** to a JSONL file (one record per line)

## Install
pip install -r requirements.txt

## Usage
from connector import run

run("https://api.example.com/items", output="items.jsonl", page_size=100, data_key="results")

- `data_key`: key holding the list in the response (leave out if the response is a plain list)
- `output`: file records are appended to
- To start over from page 1, delete `checkpoint.json` and the output file

## Run the demo
python connector.py

## Notes
The checkpoint is written after each page is saved. If the program dies in between,
that one page may be written twice on resume (at-least-once delivery).
