from django.db import models


class Driver(models.Model):
    """차량번호 4자리"""
    short_number = models.CharField(max_length=4, unique=True, verbose_name="차량 뒷번호")
    full_number = models.CharField(max_length=20, verbose_name="전체 차량번호")
    is_fixed = models.BooleanField(default=True, verbose_name="고정 차량 여부")

    def __str__(self):
        return f"{self.short_number} | {self.full_number}"


class RouteRate(models.Model):
    """단가표"""
    region = models.CharField(max_length=10, verbose_name="센터")
    arrival = models.CharField(max_length=50, verbose_name="영업소(하차지)")
    vehicle_type = models.CharField(max_length=20, verbose_name="톤수")
    is_fixed_rate = models.BooleanField(default=True, verbose_name="고정차량 단가 여부")
    price = models.IntegerField(default=0, verbose_name="단가")

    class Meta:
        unique_together = ('arrival', 'vehicle_type', 'is_fixed_rate')


class DailyOperation(models.Model):
    """일일 운행 기록"""
    date = models.DateField(verbose_name="운행 날짜")
    region = models.CharField(max_length=10, verbose_name="센터")
    ton = models.CharField(max_length=20, verbose_name="톤수")
    arrival = models.CharField(max_length=50, verbose_name="영업소")
    car_no_4 = models.CharField(max_length=4, verbose_name="차량번호 4자리")
    source_type = models.CharField(max_length=50, null=True, blank=True, default="-", verbose_name="소속")

    applied_price = models.IntegerField(default=0, verbose_name="적용 단가")
    status = models.CharField(
        max_length=10,
        choices=[('SUCCESS', '성공'), ('FAIL', '실패')],
        default='SUCCESS'
    )
    error_message = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"{self.date} | {self.arrival} | {self.car_no_4}"

class Surcharge(models.Model):
    """추가 단가 설정"""
    word = models.CharField(max_length=50, unique=True, verbose_name="괄호 내용")
    extra_price = models.IntegerField(default=0, verbose_name="추가 금액")

    def __str__(self):
        return f"{self.word} (+{self.extra_price}원)"