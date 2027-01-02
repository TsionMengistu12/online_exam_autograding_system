import json
import logging
import uuid

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def publish_result_generated(result, instructor_id=None):
    event = {
        "event_id": str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"RESULT_GENERATED:{result.attempt_id}")
        ),
        "event_type": "RESULT_GENERATED",
        "timestamp": result.graded_at.isoformat(),
        "data": {
            "result_id": str(result.id),
            "attempt_id": str(result.attempt_id),
            "exam_id": str(result.exam_id),
            "instructor_id": str(instructor_id or result.instructor_id),
            "student_id": str(result.student_id),
            "percentage": result.percentage,
            "passed": result.outcome == result.Outcome.PASS,
            "marks_obtained": result.marks_obtained,
            "total_marks": result.total_marks,
            "question_scores": [
                {
                    "question_id": str(score.exam_question_id),
                    "is_correct": score.is_correct,
                    "marks_obtained": score.marks_awarded,
                    "max_marks": score.marks_available,
                }
                for score in result.question_grades.all()
            ],
        },
    }

    if settings.RABBITMQ_URL:
        parameters = pika.URLParameters(settings.RABBITMQ_URL)
        parameters.heartbeat = 600
        parameters.blocked_connection_timeout = 30
    else:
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

    try:
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        channel.exchange_declare(
            exchange=settings.RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )
        channel.queue_declare(
            queue=settings.RABBITMQ_NOTIFICATION_QUEUE,
            durable=True,
        )
        channel.queue_bind(
            exchange=settings.RABBITMQ_EXCHANGE,
            queue=settings.RABBITMQ_NOTIFICATION_QUEUE,
            routing_key="result.generated",
        )
        channel.queue_declare(
            queue=settings.RABBITMQ_REPORTING_QUEUE,
            durable=True,
        )
        channel.queue_bind(
            exchange=settings.RABBITMQ_EXCHANGE,
            queue=settings.RABBITMQ_REPORTING_QUEUE,
            routing_key="result.generated",
        )

        channel.basic_publish(
            exchange=settings.RABBITMQ_EXCHANGE,
            routing_key="result.generated",
            body=json.dumps(event),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )

        logger.info(
            "Published RESULT_GENERATED for attempt %s",
            result.attempt_id,
        )

    finally:
        if connection and connection.is_open:
            connection.close()
