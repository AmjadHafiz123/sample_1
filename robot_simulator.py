import json, time, random, datetime
from azure.eventhub import EventHubProducerClient, EventData

CONNECTION_STRING = ""
EVENT_HUB_NAME    = "telemetryrh"

def get_payload():
    battery_pct  = round(random.uniform(5.0, 100.0), 1)
    motor_temp_c = round(random.uniform(30.0, 95.0), 1)
    vibration_hz = round(random.uniform(0.5, 12.0), 2)

    if motor_temp_c > 80.0:
        failure_type = "motor_overheat"
    elif battery_pct < 15.0:
        failure_type = "battery_failure"
    elif vibration_hz > 9.0:
        failure_type = "mechanical_wear"
    else:
        failure_type = "none"

    return {
        "robot_id":        f"WR-00{random.randint(1, 8)}",
        "timestamp_utc":   datetime.datetime.utcnow().isoformat(),
        "failure_type":    failure_type,
        "sensor_readings": {"battery_level_pct": battery_pct, "motor_temperature_c": motor_temp_c, "vibration_hz": vibration_hz},
    }

while True:
    payload = get_payload()
    with EventHubProducerClient.from_connection_string(CONNECTION_STRING, eventhub_name=EVENT_HUB_NAME) as producer:
        batch = producer.create_batch()
        batch.add(EventData(json.dumps(payload).encode("utf-8")))
        producer.send_batch(batch)
    print(f"Sent: {payload}")
    time.sleep(5 * 60)
