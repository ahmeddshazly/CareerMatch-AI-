"""Check a running foundation API without exposing response/connection details."""

import argparse
import json
import time
import urllib.error
import urllib.request


def get_status(url: str) -> tuple[int, dict]:
	try:
		with urllib.request.urlopen(url, timeout=10) as response:
			return response.status, json.load(response)
	except urllib.error.HTTPError as error:
		return error.code, json.load(error)


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--unavailable", action="store_true")
	parser.add_argument("--base-url", default="http://127.0.0.1:8000")
	args = parser.parse_args()
	deadline = time.monotonic() + 30
	expected = 503 if args.unavailable else 200
	while True:
		try:
			live_status, live_body = get_status(args.base_url + "/api/v1/health/live")
			status, body = get_status(args.base_url + "/api/v1/health")
			if live_status == 200 and live_body == {"status": "ok"} and status == expected:
				if expected == 200:
					assert body == {"status": "ok"}
				else:
					assert body["error"]["code"] == "DATABASE_UNAVAILABLE"
				print(f"Liveness is 200; readiness is {expected}.")
				return
		except (urllib.error.URLError, TimeoutError):
			pass
		if time.monotonic() >= deadline:
			raise SystemExit("Health verification failed within the 30-second budget.")
		time.sleep(0.5)


if __name__ == "__main__":
	main()
