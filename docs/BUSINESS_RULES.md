# Cell Project Business Rules

A reference for staff who register people, manage cell groups, and record meeting attendance. Reviewed on December 4, 2026, against the application and its approved specifications.

## People, members, and cell group membership

| Term | Meaning | Example |
| --- | --- | --- |
| Person | The record that identifies an individual and holds their personal details. | Correcting Ana’s name updates the name shown on records linked to her. |
| Member | A person’s church membership profile, including their entry date and attendance status. Each person can have one member profile. | Staff may mark Ana as inactive because she attends meetings occasionally. |
| Cell group membership | The period during which a member belongs to a particular cell group. It has a start date, an optional end date, and an optional role. | Ana can still belong to the same group after missing every meeting in a month. |
| Attendance | A member’s presence at a specific meeting. | Recording Ana’s attendance on May 12 counts her at that meeting and preserves her status and group membership. |

### Registration and editing

- A person’s record requires a full name, address, gender, marital status, date of birth, and phone number. Notes are optional. People who share a name can have separate records.
- To create a member, staff select a person who does not yet have a member profile. In **Members → Edit**, the name field opens with the current name. A correction applies to that same person, even if someone else has the new name. If validation fails, the previously saved details are preserved.
- An 11-digit phone number such as `11912345678` is displayed as `(11)91234-5678`. The form accepts common separators. Numbers of other lengths retain their original formatting. Editing another field preserves the stored phone number. [Person records](../person/models.py) · [Member editing](specs/004-edicao-nome-membro/spec.md) · [Phone formatting](specs/002-formato-telefone/spec.md)

## Church structure and meeting locations

| Record | Rules |
| --- | --- |
| Area | The available colors are red, yellow, blue, green, and white. Each color identifies one area. Marking an area as MAG sets its color to red. |
| Cell group | Each group belongs to one area. Groups in the MAG area require a branch, which can be MAG, OW, or A2. Groups in other areas cannot have a MAG branch. The CGSBC field is optional. |
| Host | A host record links a person to a full address. A person can have more than one host address. |
| Meeting location | Each location belongs to a cell group and has an address and an active or inactive status. The host is optional. When adding a location, staff can select a host who does not already have a location registered for that group. |
| Area overview | The member total counts active group memberships in the area. The monthly meeting total counts meetings held by those groups. |

[Areas](../areas/models.py) · [MAG branches](../mag_branches/models.py) · [Cell groups](../cells/models.py) · [Hosts](../hosts/models.py) · [Meeting locations](../cell_locations/models.py) · [Host selection](../cell_locations/templates/cell_location_create.html) · [Area overview](../areas/views.py)

## Joining, leaving, and transferring between groups

- Both regular and occasional attendees can belong to a cell group. Staff enter a start date and may assign a role. A member can have one active membership in a given group.
- The end date must fall on or after the start date. When staff close a membership without entering an end date, the system uses the current date. Meetings on either boundary date count toward attendance.
- Membership ends when the member transfers to another group or leaves the church. For a transfer, staff close the period in the original group and record the start date in the new group using the same member profile. The original group retains its attendance history.
- Membership stays open through months of absence. If a member leaves and later rejoins the same group, staff record a new membership period. Meetings held between the two periods are excluded from the member’s attendance calculation. [Membership periods](specs/001-periodo-na-celula/spec.md) · [Group membership rules](../cell_members/models.py)

## Calendar and meetings

- The calendar allows one event per date. The available event types are Cell Group, Free, and MAG. Each type is unique. A meeting is identified by **cell group and date**, so different groups can meet on the same day.
- A meeting requires an active location belonging to its group. Linking a calendar event is optional. If linked, the event and meeting must have the same date.
- Staff can mark a meeting as held only if its date is today or earlier. Attendance reports count only meetings that took place. [Event types](../event_types/models.py) · [Calendar](../calendar_events/models.py) · [Meetings](../cell_meetings/models.py)

## Attendance, absences, and monthly rates

1. **Which meetings count?** Each meeting held by the group during the member’s membership period counts once. The grid shows “Not applicable” for dates outside that period, including dates before or after a mid-month transfer.
2. **How is attendance recorded?** Staff can select or clear a member’s attendance checkbox. The **All** button marks every eligible member shown for that meeting as present. Each member has one attendance entry per meeting. Marking the same member present again keeps the meeting total unchanged.
3. **How are absences counted?** Each eligible meeting with no recorded presence counts as one absence. Staff can correct attendance later. An absence reason is optional. When a member is marked present, the reason field must be empty.
4. **How is the rate calculated?** Divide meetings attended by eligible meetings and multiply by 100. If the group met four times but only two meetings fell within the member’s membership period, attending once gives a rate of **50%**. The grid displays a dash if there were no eligible meetings.
5. **What does “Faithful” mean?** The monthly summary for each member and group assigns this classification when at least one meeting was eligible and the attendance rate was **75% or higher**. With zero eligible meetings, the summary records 0% and leaves the classification unchecked. The system calculates this classification each month. Staff set the attendance status on the member’s profile separately.

The grid calculates the selected month from meetings and membership periods. The **Monthly Attendance** list reads previously saved summaries. Saving attendance in the grid updates the individual entry and the meeting total. [Grid and attendance updates](../cell_meetings/views.py) · [Attendance validation](../meeting_attendances/models.py) · [Monthly calculation](../monthly_attendances/models.py) · [Saved summaries](../monthly_attendances/views.py)

### Occasional attendees and one-off attendance

Starting in the month when staff mark a member as an occasional attendee, the grid hides that member’s row in months with no recorded presence for as long as that status applies. **Add one-off attendance** lets staff select a member once and open their row for the month. Opening the row records nothing. Staff mark the meetings attended directly in that row, and each change saves immediately. Only meetings held during the membership period have checkboxes. If staff correct the month’s last recorded presence to an absence, the grid hides the row again. Absences still count, including in months when the member missed every meeting.

For example, an occasional attendee belongs to the same group throughout three months, with four eligible meetings each month.

| Month | Meetings attended | Absences | Attendance rate | Grid row |
| --- | ---: | ---: | ---: | --- |
| March | 1 | 3 | 25% | Visible |
| April | 0 | 4 | 0% | Hidden |
| May | 1 | 3 | 25% | Visible |

The system records attendance status by month. Changes within a month update that month’s status. A change in a later month preserves the earlier history. The separate **Meeting Attendance** form lists active members in its selector. To record attendance for an occasional attendee, use the one-off option in the monthly grid. [Approved attendance rules](specs/005-frequencia-nao-assiduos/spec.md) · [Monthly status history](../members/models.py) · [Meeting attendance form](../meeting_attendances/forms.py)

### Temporary exception for entering the 2026 worksheets

Monthly status tracking began in **December 2026** in the local deployment. While the exception is enabled, the **January through November 2026** worksheets use each member’s **current** profile status to hide occasional attendees from the grid and offer them for one-off attendance. December 2026 and later months use the status recorded in the monthly history.

When Lucas requests removal of the exception, worksheets for months before deployment will again show the members who belonged to the group during each period. Existing attendance entries, membership dates, and absence counts will be preserved. [Approved plan](specs/005-frequencia-nao-assiduos/plan.md) · [Deployment record](specs/005-frequencia-nao-assiduos/tasks.md)

## Visitors

Each visit records a person, a cell group, and a date. A person can have multiple visits. The **Became a member** field records the outcome on the visit. Staff create the person’s member profile through member registration.

The monthly grid shows one row per visitor for the selected group and month. Each row lists the number and dates of that person’s visits. A read-only check mark appears in each meeting column whose date matches a recorded visit. The grid uses member records for attendance checkboxes, meeting totals, and individual attendance rates. [Visit records](../visitors/models.py) · [Visitor operations](../visitors/views.py) · [Monthly grid](../cell_meetings/views.py)

## Leadership and ministries

A leadership assignment links a **person** to a role for a period of time. The role determines the person’s level in the hierarchy and which organizational links are required.

| Level | Role | Required assignment |
| ---: | --- | --- |
| 1 | Pastor | Area and cell group are optional |
| 2 | Area supervisor | An area |
| 3 | Cell group supervisor | At least one of the two, an area or a cell group |
| 4 | Facilitator | A cell group |
| 5 | Assistant | A cell group |

Each role has a unique title. A leadership assignment can end on or after its start date. When staff deactivate an assignment without entering an end date, the system uses the current date. [Roles and levels](../leadership_roles/models.py) · [Leadership rules](../leaderships/models.py)

Each ministry has a unique name. A member’s profile must be active to save a ministry assignment, including edits to an existing assignment. A member can have one active assignment in a given ministry. The end date must fall on or after the start date. When staff deactivate an assignment without entering an end date, the system uses the current date. [Ministries](../ministries/models.py) · [Ministry assignments](../member_ministries/models.py)

## Interpreting dashboard indicators

A cell group counts as active when it has at least one active meeting location. The active-member indicator counts member profiles marked as active. The count per group uses active group memberships, so it can include occasional attendees. To calculate visitor conversion, the system divides visits marked **Became a member** by the total number of visits recorded since the start of the month. A person with multiple visits can contribute more than once.

The home page route renders the dashboard directly and skips the function that calculates these indicators. An indicator defined in the code can therefore appear without a value on the home page. [Dashboard calculations](../app/views.py) · [Home page route](../app/urls.py)
