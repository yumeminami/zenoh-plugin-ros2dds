import json
import time
import urllib.error
import urllib.request


ROUTE_SUB_URL = "http://bridge-a:8000/@/*/ros2/route/topic/sub/gripper/button/left"
ROUTE_PUB_URL = "http://bridge-a:8000/@/*/ros2/route/topic/pub/gripper/button/left"
NODE_URL = "http://bridge-a:8000/@/*/ros2/node/**/zephyr"


def get_json(url):
    with urllib.request.urlopen(url, timeout=2.0) as response:
        raw = response.read().decode()
    return json.loads(raw)


def get_many(url):
    data = get_json(url)
    if isinstance(data, list):
        return data
    return [data]


def first_value(entries):
    for e in entries:
        if "value" in e:
            return e["value"]
    return {}


def main():
    found_stuck = False
    healthy_seen = 0

    for i in range(90):
        time.sleep(1.0)
        try:
            sub_routes = get_many(ROUTE_SUB_URL)
            pub_routes = get_many(ROUTE_PUB_URL)
            nodes = get_many(NODE_URL)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"probe {i:02d}: waiting for admin data: {exc}", flush=True)
            continue

        sub_route = first_value(sub_routes)
        pub_route = first_value(pub_routes)
        node_values = [entry.get("value", entry) for entry in nodes]
        node_has_subscriber = any(
            any(sub.get("name") == "/gripper/button/left" for sub in node.get("subscribers", []))
            for node in node_values
        )

        sub_active = sub_route.get("is_active")
        sub_local = sub_route.get("local_nodes")
        sub_remote = sub_route.get("remote_routes")
        pub_reader = pub_route.get("dds_reader")
        pub_local = pub_route.get("local_nodes")
        pub_remote = pub_route.get("remote_routes")

        print(
            f"probe {i:02d}: sub[active={sub_active} local={sub_local} remote={sub_remote}] "
            f"pub[reader={'set' if pub_reader else 'empty'} local={pub_local} remote={pub_remote}] "
            f"node_has_subscriber={node_has_subscriber}",
            flush=True,
        )

        # Bug #702 (subscriber side): route inactive with empty local_nodes but remote populated
        if sub_active is False and sub_local == [] and sub_remote and node_has_subscriber:
            found_stuck = True
            break

        # Healthy state: sub active with local+remote populated, pub has dds_reader and both sides populated
        if (
            sub_active is True
            and sub_local
            and sub_remote
            and pub_local
            and pub_remote
            and pub_reader
        ):
            healthy_seen += 1
            if healthy_seen >= 5:
                print(
                    "HEALTHY: route flow steady — sub active with local+remote, pub has dds_reader, both populated",
                    flush=True,
                )
                return

    if found_stuck:
        print("REPRODUCED: route is inactive with empty local_nodes while node graph has subscriber")
        return

    raise SystemExit("not reproduced within probe window (and never reached healthy state)")


if __name__ == "__main__":
    main()
