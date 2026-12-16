import argparse
import json
import os
from contextlib import contextmanager
from dataclasses import asdict, dataclass

import pika


@dataclass(frozen=True)
class Registration:
    event_id: str
    student_id: str
    course_id: str
    credits: int

    def __post_init__(self):
        for value in (self.event_id, self.student_id, self.course_id):
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Mã thông báo, sinh viên và môn học phải có giá trị")
        if type(self.credits) is not int or self.credits <= 0:
            raise ValueError("Số tín chỉ phải là số nguyên dương")

    def json(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    def __str__(self):
        return f"event_id={self.event_id} | SV={self.student_id} | môn={self.course_id}"


@contextmanager
def open_exchange():
    exchange = os.environ.get("LAB_EXCHANGE", "registrations")
    url = os.environ.get("LAB_AMQP_URL", "amqp://guest:guest@127.0.0.1:5672/%2F")
    with pika.BlockingConnection(pika.URLParameters(url)) as connection:
        channel = connection.channel()
        channel.exchange_declare(exchange=exchange, exchange_type="fanout", durable=True)
        yield channel, exchange


def publish(event):
    with open_exchange() as (channel, exchange):
        channel.confirm_delivery()
        channel.basic_publish(
            exchange=exchange,
            routing_key="",
            body=event.json().encode("utf-8"),
            properties=pika.BasicProperties(
                content_type="application/json", message_id=event.event_id,
                delivery_mode=pika.DeliveryMode.Persistent,
            ),
            mandatory=True,
        )


def consume(label, subscription, handle):
    parser = argparse.ArgumentParser(description=label)
    parser.add_argument("--queue", help="Dùng queue này thay cho queue riêng")
    args = parser.parse_args()

    def receive(channel, delivery, properties, body):
        try:
            event = Registration(**json.loads(body))
        except (ValueError, TypeError) as error:
            print(f"[{label}] Thông báo không hợp lệ: {error}", flush=True)
            channel.basic_reject(delivery.delivery_tag, requeue=False)
            return
        result = handle(event)
        print(f"[{label}] {event} | {result}", flush=True)
        channel.basic_ack(delivery.delivery_tag)

    try:
        with open_exchange() as (channel, exchange):
            queue = args.queue or f"{exchange}.{subscription}"
            channel.queue_declare(queue=queue, durable=True)
            channel.queue_bind(queue=queue, exchange=exchange)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=queue, on_message_callback=receive, auto_ack=False)
            print(f"[{label}] Đang nghe queue={queue}", flush=True)
            channel.start_consuming()
    except KeyboardInterrupt:
        pass
