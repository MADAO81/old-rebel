from django.db import models

class Bike(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название модели')
    code = models.CharField(max_length=20, verbose_name='Код (FXD, FXDB и т.д.)')
    slug = models.SlugField(unique=True, verbose_name='ЧПУ (ссылка)')
    years = models.CharField(max_length=50, verbose_name='Годы выпуска')
    engine = models.CharField(max_length=100, verbose_name='Двигатель')
    description = models.TextField(verbose_name='Описание')
    image = models.ImageField(upload_to='bikes/', blank=True, null=True, verbose_name='Фото')
    photo_credit = models.CharField(max_length=200, blank=True, verbose_name='Автор фото')
    is_predecessor = models.BooleanField(default=False, verbose_name='Это предшественник? (FXR)')
    previous_model = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Предшественник (если есть)'
    )

    class Meta:
        verbose_name = 'Мотоцикл'
        verbose_name_plural = 'Мотоциклы'

    def __str__(self):
        return f"{self.name} ({self.code})"


class BikePhoto(models.Model):
    bike = models.ForeignKey(
        Bike,
        on_delete=models.CASCADE,
        related_name='photos',
        verbose_name='Мотоцикл',
    )
    image = models.ImageField(upload_to='bikes/gallery/', verbose_name='Фото')
    thumb = models.ImageField(upload_to='bikes/gallery/thumbs/', blank=True, verbose_name='Миниатюра')
    caption = models.CharField(max_length=200, blank=True, verbose_name='Подпись')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        verbose_name = 'Фото модели'
        verbose_name_plural = 'Фото модели'
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.bike.code} — фото {self.order or self.id}"