import pandas as pd

from django.contrib import messages
from django.core.files.storage import default_storage
from django.shortcuts import render, redirect

from .forms import CSVUploadForm
from .models import Expense, Anomaly


# Home page - just shows the project title and a button to go to the upload page
def home(request):
    return render(request, 'dlapp/home.html')


# Handles CSV upload and processes it into the database
def upload_csv(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)

        if form.is_valid():
            csv_file = request.FILES['csv_file']

            # Make sure the uploaded file is actually a CSV file
            if not csv_file.name.lower().endswith('.csv'):
                messages.error(request, 'Please upload a file with a .csv extension.')
                return redirect('upload_csv')

            # Save a copy of the uploaded file under MEDIA_ROOT/csv_uploads/
            saved_path = default_storage.save(f'csv_uploads/{csv_file.name}', csv_file)

            # Read the stored CSV file into a Pandas DataFrame
            df = pd.read_csv(default_storage.path(saved_path))

            # Required columns expected in the CSV file
            required_columns = ['date', 'user_name', 'category', 'amount', 'description']
            if list(df.columns) != required_columns:
                messages.error(
                    request,
                    f'CSV must have these columns in order: {", ".join(required_columns)}'
                )
                return redirect('upload_csv')

            # Find rows that have any missing values
            missing_mask = df.isnull().any(axis=1)

            # Find rows that are exact duplicates of an earlier row
            duplicate_mask = df.duplicated()

            anomaly_count = 0

            # Go through every row of the CSV one by one
            for index, row in df.iterrows():
                row_number = index + 2  # +2 = +1 for header row, +1 for 1-based numbering

                # Anomaly 1: Missing values in the row
                if missing_mask.loc[index]:
                    Anomaly.objects.create(
                        row_number=row_number,
                        issue_type='Missing Value',
                        action_taken='Row skipped'
                    )
                    anomaly_count += 1
                    continue

                # Anomaly 2: Row is a duplicate of a previous row
                if duplicate_mask.loc[index]:
                    Anomaly.objects.create(
                        row_number=row_number,
                        issue_type='Duplicate Row',
                        action_taken='Row skipped'
                    )
                    anomaly_count += 1
                    continue

                amount = float(row['amount'])

                # Anomaly 3: Negative expense amount
                if amount < 0:
                    Anomaly.objects.create(
                        row_number=row_number,
                        issue_type='Negative Amount',
                        action_taken='Converted to positive value'
                    )
                    anomaly_count += 1
                    amount = abs(amount)

                # Save the (corrected) record into the Expense table
                Expense.objects.create(
                    date=row['date'],
                    user_name=row['user_name'],
                    category=row['category'],
                    amount=amount,
                    description=row['description']
                )

            messages.success(
                request,
                f'CSV processed successfully. {anomaly_count} anomaly(ies) found.'
            )
            return redirect('dashboard')
    else:
        form = CSVUploadForm()

    return render(request, 'dlapp/upload.html', {'form': form})


# Dashboard page - shows totals and tables of records and anomalies
def dashboard(request):
    expenses = Expense.objects.all().order_by('-date')
    anomalies = Anomaly.objects.all().order_by('row_number')

    total_records = expenses.count()
    total_expenses = sum(expense.amount for expense in expenses)
    total_anomalies = anomalies.count()

    context = {
        'expenses': expenses,
        'anomalies': anomalies,
        'total_records': total_records,
        'total_expenses': total_expenses,
        'total_anomalies': total_anomalies,
    }
    return render(request, 'dlapp/dashboard.html', context)
