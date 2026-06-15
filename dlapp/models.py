from django.db import models


# Stores each expense record read from the uploaded CSV file
class Expense(models.Model):
    date = models.DateField()
    user_name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.user_name} - {self.category} - {self.amount}"


# Stores details of any anomaly found while processing the CSV file
class Anomaly(models.Model):
    row_number = models.IntegerField()
    issue_type = models.CharField(max_length=100)
    action_taken = models.CharField(max_length=255)

    def __str__(self):
        return f"Row {self.row_number}: {self.issue_type}"
