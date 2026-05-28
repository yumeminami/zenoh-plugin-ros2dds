# Issue 702 Reproducer

This compose setup reproduces a same-named ROS 2 subscriber restart against two
`zenoh-bridge-ros2dds` instances without `network_mode: host`.

It uses three ordinary Docker bridge networks:

- `ros-a`: bridge A plus the restarting subscriber.
- `ros-b`: bridge B plus the publisher.
- `zenoh`: TCP connectivity between bridge A and bridge B.

The two ROS sides use different `ROS_DOMAIN_ID` values so DDS cannot route
directly between the sides. The topic should cross only through Zenoh.

## Run

```sh
cd repro/issue-702
docker compose up --build --abort-on-container-exit --exit-code-from probe
```

The bridge image is built from this repository inside
`ros:humble-ros-core-jammy`, then reused for both bridge and ROS node
containers.

To rebuild only the image:

```sh
docker compose build bridge-a
```

The probe exits successfully when it sees the issue signature:

```text
is_active=false, local_nodes=[], remote_routes populated, node graph has /zephyr subscriber
```

Clean up:

```sh
docker compose down -v
```
