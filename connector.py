import json
import os
import time

import requests


def get_with_retry(url, params=None, max_retries=5, base_delay=1):
    """GET with exponential backoff (1s, 2s, 4s, 8s...) on network errors, 429 and 5xx."""
    for attempt in range(max_retries + 1):
        try:
            resp = requests.get(url, params=params, timeout=30)
            if resp.status_code != 429 and resp.status_code < 500:
                resp.raise_for_status()  # other 4xx errors fail immediately
                return resp.json()
            error = f"HTTP {resp.status_code}"
        except (requests.ConnectionError, requests.Timeout) as e:
            error = str(e)

        if attempt == max_retries:
            raise RuntimeError(f"Failed after {max_retries} retries: {error}")
        delay = base_delay * 2 ** attempt
        print(f"Retry {attempt + 1}/{max_retries} in {delay}s ({error})")
        time.sleep(delay)


def load_checkpoint(path):
    """Return the last page that was fully saved (0 if starting fresh)."""
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)["last_page"]
    return 0


def save_checkpoint(path, page):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"last_page": page}, f)
    os.replace(tmp, path)  # atomic, so a crash can't leave a half-written checkpoint


def run(url, output="output.jsonl", checkpoint="checkpoint.json",
        page_size=100, data_key=None):
    """Fetch every page from `url`, append records to `output`, resume from checkpoint."""
    page = load_checkpoint(checkpoint) + 1
    total = 0

    with open(output, "a", encoding="utf-8") as f:
        while True:
            payload = get_with_retry(url, {"page": page, "limit": page_size})
            records = payload[data_key] if data_key else payload
            if not records:
                break

            for record in records:
                f.write(json.dumps(record) + "\n")
            f.flush()
            save_checkpoint(checkpoint, page)  # only after the page is written

            total += len(records)
            print(f"Page {page}: saved {len(records)} records")
            page += 1

    print(f"Done. {total} records saved to {output}")


if __name__ == "__main__":
    run("https://jsonplaceholder.typicode.com/posts", page_size=25)
