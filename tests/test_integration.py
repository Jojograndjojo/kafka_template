import pytest
import time
import subprocess
import uuid
from confluent_kafka import Producer, Consumer, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic, NewPartitions, AclBinding, ResourceType, ResourcePatternType, AclOperation, AclPermissionType

# Constants matching docker-compose
BOOTSTRAP_SERVERS = "localhost:9094"
ADMIN_CONFIG = {
    'bootstrap.servers': BOOTSTRAP_SERVERS,
    'security.protocol': 'SASL_PLAINTEXT',
    'sasl.mechanism': 'PLAIN',
    'sasl.username': 'admin',
    'sasl.password': 'admin-secret',
}
USER_CONFIG = {
    'bootstrap.servers': BOOTSTRAP_SERVERS,
    'security.protocol': 'SASL_PLAINTEXT',
    'sasl.mechanism': 'PLAIN',
    'sasl.username': 'user',
    'sasl.password': 'password',
    'group.id': 'test-group',
    'auto.offset.reset': 'earliest'
}

@pytest.fixture(scope="module")
def kafka_stack():
    # Setup: Start Kafka
    print("Starting Kafka stack...")
    subprocess.run(["docker-compose", "up", "-d", "--wait"], check=True)
    
    # Wait a bit for actual readiness (broker availability for connections)
    time.sleep(5)
    
    yield
    
    # Teardown
    print("Stopping Kafka stack...")
    # subprocess.run(["docker-compose", "down"], check=True) # Optional: keep up for debug?

def test_authorized_publish_subscribe(kafka_stack):
    topic = f"test-topic-{uuid.uuid4()}"
    
    # 1. Admin creates topic and ACLs
    admin = AdminClient(ADMIN_CONFIG)
    
    # Create Topic
    fs = admin.create_topics([NewTopic(topic, num_partitions=1, replication_factor=1)])
    for t, f in fs.items():
        try:
            f.result()  # The result itself is None
            print(f"Topic {topic} created")
        except Exception as e:
            pytest.fail(f"Failed to create topic: {e}")

    # Create ACLs for 'user'
    # Resource: Topic
    acl_binding = AclBinding(
        ResourceType.TOPIC, topic, ResourcePatternType.LITERAL,
        "User:user", "*", AclOperation.ALL, AclPermissionType.ALLOW
    )
    # Resource: Group (for consumer)
    acl_binding_group = AclBinding(
        ResourceType.GROUP, "test-group", ResourcePatternType.LITERAL,
        "User:user", "*", AclOperation.ALL, AclPermissionType.ALLOW
    )

    fs = admin.create_acls([acl_binding, acl_binding_group])
    for a, f in fs.items():
        try:
            f.result()
            print(f"ACL created for {a}")
        except Exception as e:
            pytest.fail(f"Failed to create ACL: {e}")

    # Allow some propagation time for ACLs
    time.sleep(2)

    # 2. User publishes message (using our Wrapper - to be implemented)
    # Importing here to verify it exists
    from examples.basic_client import KafkaTemplateClient
    
    client = KafkaTemplateClient(USER_CONFIG)
    message_key = "key"
    message_value = "hello secure world"
    
    # Publish
    client.publish(topic, key=message_key, value=message_value)
    client.flush()

    # 3. User subscribes and consumes
    # We use a raw consumer or the client if it supports it. Let's assume client supports it.
    client.subscribe([topic])
    
    msg = client.poll(timeout=10.0)
    assert msg is not None
    assert msg.error() is None
    assert msg.value().decode('utf-8') == message_value
    
    client.close()
