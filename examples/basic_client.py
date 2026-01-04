from confluent_kafka import Producer, Consumer, KafkaException, KafkaError

class KafkaTemplateClient:
    def __init__(self, config):
        """
        Initialize the Kafka client.
        config: dict containing configuration for Producer and Consumer.
                Must include 'bootstrap.servers' and security configs.
        """
        self.config = config.copy()
        
        # Producer instance
        self.producer = Producer(self.config)
        
        # Consumer instance (lazy init or init here?)
        # For simplicity, we create independent instances or shared config.
        # Consumer requires group.id, Publisher might not.
        self.consumer = None
        self.topics = []

    def publish(self, topic, key, value):
        """
        Publish a message to a topic.
        """
        def delivery_report(err, msg):
            if err is not None:
                print(f"Message delivery failed: {err}")
            else:
                print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

        # Produce asynchronously
        # Value and key should be bytes or strings
        self.producer.produce(topic, key=key, value=value, callback=delivery_report)
        # We don't flush here strictly unless requested, but to be safe for simple usage:
        self.producer.poll(0)

    def flush(self, timeout=-1):
        self.producer.flush(timeout)

    def subscribe(self, topics):
        """
        Subscribe to a list of topics.
        """
        if not self.consumer:
            # Create consumer only if needed, ensuring group.id is in config
            if 'group.id' not in self.config:
                raise ValueError("group.id must be present in config for Consumer")
            self.consumer = Consumer(self.config)
        
        self.consumer.subscribe(topics)
        self.topics = topics

    def poll(self, timeout=1.0):
        """
        Poll for new messages.
        """
        if self.consumer:
            return self.consumer.poll(timeout)
        return None

    def close(self):
        """
        Close resources.
        """
        self.flush()
        if self.consumer:
            self.consumer.close()
