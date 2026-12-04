from zoneinfo import ZoneInfo

from django.db import models, transaction
from django.utils import timezone

from app.basemodel import BaseModel
from person.models import Person


class Member(BaseModel):
    """
    Church members linked to a person record
    """

    person = models.OneToOneField(
        Person,
        on_delete=models.CASCADE,  # Se deletar Person, deleta Member também
        related_name="member_profile",
        verbose_name="Pessoa",
    )
    is_active = models.BooleanField(
        default=True, db_index=True, verbose_name="Ativo"
    )
    entry_date = models.DateField(verbose_name="Data de Entrada")
    notes = models.TextField(blank=True, verbose_name="Observações")

    class Meta:
        db_table = 'member'
        verbose_name = 'Membro'
        verbose_name_plural = 'Membros'
        ordering = ['person__full_name']
        indexes = [
            models.Index(fields=['person']),
            models.Index(fields=['is_active']),
        ]

    @transaction.atomic
    def save(self, *args, **kwargs):
        fields = kwargs.get('update_fields')
        track_status = fields is None or 'is_active' in fields
        previous = None
        if track_status and not self._state.adding:
            previous = Member.objects.select_for_update().values_list(
                'is_active', flat=True
            ).get(pk=self.pk)
        super().save(*args, **kwargs)
        if track_status and previous != self.is_active:
            month = timezone.localdate(timezone=ZoneInfo('America/Sao_Paulo')).replace(day=1)
            MemberAttendanceStatus.objects.update_or_create(
                member=self, month=month, defaults={'is_active': self.is_active}
            )

    def __str__(self):
        return self.person.full_name

    @property
    def full_name(self):
        """Returns the member's full name"""
        return self.person.full_name

    @property
    def age(self):
        """Returns the member's age"""
        return self.person.age


class MemberAttendanceStatus(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    month = models.DateField()
    is_active = models.BooleanField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['member', 'month'], name='unique_member_status_month'),
        ]


class AttendanceHistoryStart(models.Model):
    """Month when the monthly attendance history was initialized."""
    month = models.DateField(primary_key=True)
