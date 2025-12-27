from django.db import models


class APIEndpoint(models.Model):
    """API هایی که میخوایم مانیتور کنیم"""
    name = models.CharField(max_length=100, verbose_name='نام')
    url = models.URLField(verbose_name='آدرس')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    check_interval = models.IntegerField(default=60, verbose_name='بازه چک (ثانیه)')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = 'API'
        verbose_name_plural = 'API ها'


class APILog(models.Model):
    """لاگ هر درخواست به API"""
    STATUS_CHOICES = [
        ('success', 'موفق'),
        ('error', 'خطا'),
        ('timeout', 'تایم‌اوت'),
    ]
    
    endpoint = models.ForeignKey(APIEndpoint, on_delete=models.CASCADE, related_name='logs')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    status_code = models.IntegerField(null=True, blank=True, verbose_name='کد وضعیت')
    response_time = models.FloatField(verbose_name='زمان پاسخ (ms)')
    error_message = models.TextField(blank=True, verbose_name='پیام خطا')
    checked_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان چک')
    
    def __str__(self):
        return f"{self.endpoint.name} - {self.status} - {self.checked_at}"
    
    class Meta:
        verbose_name = 'لاگ'
        verbose_name_plural = 'لاگ‌ها'
        ordering = ['-checked_at']


class Alert(models.Model):
    """هشدارها"""
    LEVEL_CHOICES = [
        ('info', 'اطلاع'),
        ('warning', 'هشدار'),
        ('critical', 'بحرانی'),
    ]
    
    endpoint = models.ForeignKey(APIEndpoint, on_delete=models.CASCADE, related_name='alerts')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    message = models.TextField(verbose_name='پیام')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.level}: {self.message[:50]}"
    
    class Meta:
        verbose_name = 'هشدار'
        verbose_name_plural = 'هشدارها'
        ordering = ['-created_at']