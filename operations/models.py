from django.db import models


class Driver(models.Model):
    short_number = models.CharField(max_length=4, unique=True, verbose_name="차량 뒷번호")
    full_number = models.CharField(max_length=20, verbose_name="전체 차량번호")
    is_fixed = models.BooleanField(default=True, verbose_name="고정 차량 여부")

    def __str__(self):
        return f"{self.short_number} | {self.full_number}"


class RouteRate(models.Model):
    REGION_CHOICES = [('아산', '아산'), ('대전', '대전')]
    TON_CHOICES = [('5', '5톤'), ('8', '8톤'), ('11', '11톤')]

    region = models.CharField(max_length=10, choices=REGION_CHOICES, verbose_name="센터")
    arrival = models.CharField(max_length=50, verbose_name="도착지", help_text="괄호를 제외한 순수 명칭")
    vehicle_type = models.CharField(max_length=20, choices=TON_CHOICES, verbose_name="톤수")
    is_fixed_rate = models.BooleanField(default=True, verbose_name="고정차 여부")

    buy_price = models.IntegerField(default=0, verbose_name="매입 단가", help_text="지불할 금액")
    sell_price = models.IntegerField(default=0, verbose_name="매출 단가", help_text="청구할 금액")

    class Meta:
        unique_together = ('region', 'arrival', 'vehicle_type', 'is_fixed_rate')
        verbose_name = "단가 마스터"
        verbose_name_plural = "단가 마스터"

    def __str__(self):
        car_type = "고정" if self.is_fixed_rate else "용차"
        return f"[{self.region}] {self.arrival} ({self.vehicle_type}) - {car_type}"


class DailyOperation(models.Model):
    date = models.DateField(verbose_name="운행 날짜")
    region = models.CharField(max_length=10, verbose_name="센터")
    ton = models.CharField(max_length=20, verbose_name="톤수")
    arrival = models.CharField(max_length=100, verbose_name="하차지")
    car_no_4 = models.CharField(max_length=50, verbose_name="차량번호")
    source_type = models.CharField(max_length=50, null=True, blank=True, default="-", verbose_name="소속")
    buy_price = models.IntegerField(default=0, verbose_name="매입가")
    sell_price = models.IntegerField(default=0, verbose_name="매출가")

    status = models.CharField(
        max_length=10,
        choices=[('SUCCESS', '성공'), ('FAIL', '실패')],
        default='SUCCESS'
    )
    error_message = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"{self.date} | {self.arrival} | {self.car_no_4}"

    @property
    def margin(self):
        return self.sell_price - self.buy_price


class Surcharge(models.Model):
    word = models.CharField(max_length=50, unique=True, verbose_name="매칭 단어", help_text="괄호 안의 내용 (예: 야간, 대전발)")
    extra_buy_price = models.IntegerField(default=0, verbose_name="매입 추가금")
    extra_sell_price = models.IntegerField(default=0, verbose_name="매출 추가금")

    def __str__(self):
        return f"{self.word} (매입:+{self.extra_buy_price} / 매출:+{self.extra_sell_price})"