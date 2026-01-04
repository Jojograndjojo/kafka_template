import time
import sys
import os

# Ensure we can import the client from current directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples.basic_client import KafkaTemplateClient

def main():
    print("Starting Demo App...")
    
    # Configuration
    # Note: In a real app, load these from environment variables
    config = {
        'bootstrap.servers': 'localhost:9094',
        'security.protocol': 'SASL_PLAINTEXT',
        'sasl.mechanism': 'PLAIN',
        'sasl.username': 'user',
        'sasl.password': 'password',
        'group.id': 'demo-group',
        'auto.offset.reset': 'earliest'
    }

    client = KafkaTemplateClient(config)
    topic = "demo-topic"

    print(f"Publishing messages to {topic}...")
    try:
        # Publish some messages
        for i in range(5):
            key = f"key-{i}"
            value = f"Hello Kafka {i}"
            client.publish(topic, key=key, value=value)
            print(f"Sent: {key}={value}")
        
        client.flush()
        print("Messages flushed.")

        # Subscribe and Consume
        print("Subscribing and Consuming...")
        client.subscribe([topic])

        start_time = time.time()
        msg_count = 0
        while time.time() - start_time < 10: # Run for 10 seconds
            msg = client.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                print(f"Consumer error: {msg.error()}")
                continue
            
            print(f"Received: {msg.key().decode()}={msg.value().decode()}")
            msg_count += 1
            if msg_count >= 5:
                # We received our messages (or previous ones)
                print("Received expected messages.")
                break
                
    except KeyboardInterrupt:
        print("Aborted by user")
    finally:
        client.close()
        print("Client closed.")

if __name__ == "__main__":
    main()
