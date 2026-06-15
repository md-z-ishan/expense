from django import forms


# Simple form with a single file field used to upload the CSV file
class CSVUploadForm(forms.Form):
    csv_file = forms.FileField(
        label="Select CSV file",
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )
