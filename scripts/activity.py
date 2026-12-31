"""Refresh the animated contribution panels only."""
import json
import subprocess
from signal_render import render

query = """query {
  user(login:"iAm-182") {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { weekday contributionLevel } } }
    }
  }
}"""
response = subprocess.check_output(['gh', 'api', 'graphql', '-f', 'query=' + query])
collection = json.loads(response)['data']['user']['contributionsCollection']
weeks = collection['contributionCalendar']['weeks']
days = [day for week in weeks for day in week['contributionDays']][-365:]
assert len(days) == 365
cells = {divmod(i, 7): day for i, day in enumerate(days, days[0]['weekday'])}
for theme in ('dark', 'light'):
    render(cells, theme)
