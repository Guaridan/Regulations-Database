# Legal Regulation Registry

A practical web project for monitoring and managing legal regulations from various regions of the world. Built with simplicity and speed in mind, using a modern approach with HTMX.

## **What can this app do?**

Fast Filtering with HTMX: Dynamic search and filters that work without reloading the page.
Dashboard with Charts: Simple statistics based on Chart.js showing where the regulations come from.
Data Management: Full data handling including adding, editing, and deleting legal acts.
Calendar: A clear monthly view using FullCalendar making it easy to track effective dates of regulations.
CSV Import and Export: Ability to quickly download data to a file or upload a batch of new regulations.
History of Changes: Saving information about who added or deleted a regulation and when.

Technologies used:

* Backend: Python, Django
* Database: SQLite
* Frontend: HTML, CSS, a bit of JavaScript
* Key libraries: HTMX, FullCalendar, Chart.js, django-countries

## How to run it locally?

First, clone the repository and navigate to the project folder.
Next, create a virtual environment using `python -m venv venv` and activate it.
Install the required packages by running `pip install -r requirements.txt`.

Prepare the database by running `python manage.py makemigrations` and `python manage.py migrate`.

Create an admin account with `python manage.py createsuperuser`.

Finally, start the server using `python manage.py runserver`.




Requirements.txt content:

- Django>=5.0
- django-countries
- python-decouple
