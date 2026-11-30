from django.db import models


class ComparisonArticle(models.Model):
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    slug = models.SlugField(unique=True, verbose_name='ЧПУ (ссылка)')
    preview = models.TextField(max_length=300, verbose_name='Анонс')
    content = models.TextField(verbose_name='Полный текст')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Сравнительная статья'
        verbose_name_plural = 'Сравнительные статьи'
        ordering = ['order']

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name='Имя')
    email = models.EmailField(verbose_name='Email')
    message = models.TextField(verbose_name='Сообщение')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отправки')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.email})"


class CookieConsent(models.Model):
    """Хранит доказательства согласия на обработку cookie (152-ФЗ)."""
    ip_address = models.GenericIPAddressField(verbose_name='IP-адрес')
    user_agent = models.TextField(verbose_name='User-Agent')
    consent_given = models.BooleanField(verbose_name='Согласие дано')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата и время')

    class Meta:
        verbose_name = 'Согласие на cookie'
        verbose_name_plural = 'Согласия на cookie'
        ordering = ['-created_at']

    def __str__(self):
        status = 'Принято' if self.consent_given else 'Отклонено'
        return f"{self.ip_address} — {status} — {self.created_at:%d.%m.%Y %H:%M}"