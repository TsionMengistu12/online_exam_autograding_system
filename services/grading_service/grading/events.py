import json
import logging

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def publish_grade_notification(result):
    event = {
        "event_id": f"result-graded:{result.attempt_id}",
        "recipient_id": str(result.student_id),
        "title": "Exam graded",
        "message": (
            f"Your exam has been graded. You received "
            f"{result.marks_obtained} out of {result.total_marks} marks "
            f"({result.percentage}%)."
        ),
        "notification_type": "EXAM_GRADED",
        "related_object_id": str(result.exam_id),
    }

    credentials = pika.PlainCredentials(
        settings.RABBITMQ_USER,
        settings.RABBITMQ_PASSWORD,
    )

    parameters = pika.ConnectionParameters(
        host=settings.RABBITMQ_HOST,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=30,
    )

    connection = None

    try:
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        channel.exchange_declare(
            exchange=settings.RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )

        channel.basic_publish(
            exchange=settings.RABBITMQ_EXCHANGE,
            routing_key="result.graded",
            body=json.dumps(event),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )

        logger.info(
            "Published grading event for attempt %s",
            result.attempt_id,
        )

    finally:
        if connection and connection.is_open:
            connection.close()
