from datetime import timedelta

from rest_framework import viewsets
from rest_framework.generics import CreateAPIView, DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated

from materials.serializer import CourseSerializer, CourseWithLessonsSerializer, LessonSerializer
from users.permission import IsModer, IsOwner

from .models import Course, Lesson
from .paginators import LessonPagination
from .tasks import send_course_update_emails


class CourseViewSet(viewsets.ModelViewSet):

    serializer_class = CourseSerializer
    queryset = Course.objects.all()
    pagination_class = LessonPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Course.objects.none()
        if self.request.user.groups.filter(name="moders").exists():
            return Course.objects.all()
        return Course.objects.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseWithLessonsSerializer
        return CourseSerializer

    def perform_create(self, serializer):
        course = serializer.save()
        course.owner = self.request.user
        course.save()

    def get_permissions(self):
        if self.action == "create":
            self.permission_classes = (
                IsAuthenticated,
                ~IsModer,
            )
        elif self.action in ["update", "partial_update", "retrieve"]:
            self.permission_classes = (
                IsAuthenticated,
                IsModer | IsOwner,
            )
        elif self.action == "destroy":
            self.permission_classes = (
                IsAuthenticated,
                ~IsModer,
                IsOwner,
            )
        return super().get_permissions()

    def perform_update(self, serializer):
        """ПЕсли прошло больше 4 часов с момента последнего изменения курса - отправляет письмо.
        Если нет - просто сохраняет изменения"""
        course_last_update = serializer.instance.updated_at
        course = serializer.save()
        course_current_update = course.updated_at

        time_since_last_update = course_current_update - course_last_update

        if time_since_last_update > timedelta(hours=4):
            send_course_update_emails.delay(course.pk)


class LessonCreateApiView(CreateAPIView):
    """Контроллер для создания уроков. Только для авторизованных и НЕ модераторов"""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer]

    def perform_create(self, serializer):
        lesson = serializer.save()
        lesson.owner = self.request.user
        lesson.save()


class LessonListApiView(ListAPIView):
    """Контроллер для просмотра списка уроков. Увидеть можно только свои уроки"""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    pagination_class = LessonPagination

    def get_queryset(self):
        if self.request.user.groups.filter(name="moders").exists():
            return Lesson.objects.all().order_by("pk")
        return Lesson.objects.filter(owner=self.request.user).order_by("pk")


class LessonRetrieveApiView(RetrieveAPIView):
    """Контроллер для просмотра деталей уроков. Только для модераторов"""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [
        IsAuthenticated,
        IsModer | IsOwner,
    ]


class LessonUpdateApiView(UpdateAPIView):
    """Контроллер для обновления данных уроков. Только для модераторов
    Изменение урока изменяет дату последнего обновления курса.
    Отправляет сообщение с уведомлением об изменении курса"""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [
        IsAuthenticated,
        IsModer | IsOwner,
    ]

    def perform_update(self, serializer):
        """При изменении урока добавляет изменение курса. Если курс при этом не был изменен в течении последних
        4 часов, то отправляет сообщение об изменении курса"""
        lesson = serializer.save()
        course = lesson.course
        if course is not None:
            # Последнее обновление у курса до текущего обновления урока
            course_last_update = course.updated_at
            course.save(update_fields=["updated_at"])
            course_current_update = course.updated_at

            time_since_last_update = course_current_update - course_last_update

            if time_since_last_update > timedelta(hours=4):
                send_course_update_emails.delay(course.pk)


class LessonDestroyApiView(DestroyAPIView):
    """Контроллер для обновления удаления уроков. Только для владельцев и НЕ модераторов"""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer, IsOwner]
