# Your own agent

> Call the device API from your own code, no MCP needed.

If your agent is your own code, you can skip MCP and call the lab directly. Three endpoints cover everything:

```python title="Python"
import os, requests

LAB = os.environ["MHS_URL"]      # your agent link

devices = requests.get(f"{LAB}/devices").json()["devices"]
print([d["id"] for d in devices])

r = requests.post(f"{LAB}/write", json={"device": "cobot", "command": "pick", "params": {"slot": "feeder.A1"}},
                  headers={"x-corantic-line": "7"})
print(r.status_code, r.json())

grip = requests.post(f"{LAB}/read", json={"key": "cobot.grip"}).json()["value"]
print("part on the gripper" if grip == 1 else "the pick didn't happen")
```
```javascript title="JavaScript"
const LAB = process.env.MHS_URL; // your agent link

const { devices } = await (await fetch(`${LAB}/devices`)).json();
console.log(devices.map((d) => d.id));

const r = await fetch(`${LAB}/write`, {
  method: "POST",
  headers: { "content-type": "application/json", "x-corantic-line": "7" },
  body: JSON.stringify({ device: "cobot", command: "pick", params: { slot: "feeder.A1" } }),
});
console.log(r.status, await r.json());

const grip = (await (await fetch(`${LAB}/read`, {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ key: "cobot.grip" }),
})).json()).value;
console.log(grip === 1 ? "part on the gripper" : "the pick didn't happen");
```
```bash title="curl"
curl https://app.corantic.com/a/YOUR-LAB-TOKEN/devices
curl -X POST https://app.corantic.com/a/YOUR-LAB-TOKEN/write -H 'content-type: application/json' \
  -d '{"device": "cobot", "command": "pick", "params": {"slot": "feeder.A1"}}'
curl -X POST https://app.corantic.com/a/YOUR-LAB-TOKEN/read -H 'content-type: application/json' -d '{"key": "cobot.grip"}'
```
## Already written for the lab gateway?

Agents written for the lab gateway's HTTP API read its address from `MHS_URL`. Point that at your agent link and nothing else changes:

```bash
export MHS_URL=https://app.corantic.com/a/YOUR-LAB-TOKEN
```

## Good habits

- **Send a User-Agent.** `requests`, `httpx`, Node and curl send one already. Python's built-in `urllib` sends `Python-urllib`, which the lab's edge blocks with `403`, so set your own.
- **Tag each write with its line** in `x-corantic-line`, and the console ties every call, and every missed failure, to a line. See [line tracing](https://docs.corantic.com/api/line-tracing/).
- **Check sensors after commands.** A `200` only means the instrument says it worked. See [catch failures](https://docs.corantic.com/guides/catch-failures/).
- **Have a whole program?** Send the file to `POST /program` instead of one call at a time: G-code, URScript or an Opentrons protocol. You get the controller's answer back. See [run a program](https://docs.corantic.com/api/program/).
