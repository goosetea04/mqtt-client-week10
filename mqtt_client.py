import paho.mqtt.client as mqtt
import time

BROKER = "localhost"
QOS = 2

TOPIC_LAB = "comp3310/lab"
TOPIC_CONTENT = "comp3310/content"
TOPIC_COUNTER = "comp3310/counter"

# Track which topics have received at least one message
received = {
    TOPIC_LAB: False,
    TOPIC_CONTENT: False,
}

# Ensure we only publish once
published = False  

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print("Connected to MQTT broker.")
        client.subscribe(TOPIC_LAB, qos=QOS)
        client.subscribe(TOPIC_CONTENT, qos=QOS)
        print(f"Subscribed to '{TOPIC_LAB}' and '{TOPIC_CONTENT}' (QoS {QOS})")
        print("Waiting for messages on both topics...\n")
    else:
        print(f"Connection failed with code {rc}")


def on_message(client, userdata, msg):
    global published

    topic = msg.topic
    message = msg.payload.decode("utf-8")

    if topic == TOPIC_LAB:
        print(f"Received message: {message} on lab topic")
        received[TOPIC_LAB] = True
    elif topic == TOPIC_CONTENT:
        print(f"Received message: {message} on content topic")
        received[TOPIC_CONTENT] = True

    # Once both topics have been received, publish counter (only once)
    if all(received.values()) and not published:
        published = True
        print(f"\nBoth topics received. Publishing 1-10 to '{TOPIC_COUNTER}'...\n")
        for i in range(1, 11):
            client.publish(TOPIC_COUNTER, str(i), qos=QOS)
            print(f"Published: {i} -> {TOPIC_COUNTER}")
            time.sleep(0.1)
        print("\nDone publishing. Continuing to listen (Ctrl+C to exit).")


def main():
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        # Older paho-mqtt (<= 1.x)
        client = mqtt.Client()

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, port=1883, keepalive=60)
    except ConnectionRefusedError:
        print("ERROR: Could not connect to the MQTT broker at localhost.")
        print("Make sure mosquitto (or another broker) is running:")
        print("  sudo systemctl start mosquitto")
        print("  # or: mosquitto -v")
        return

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nExiting.")
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()