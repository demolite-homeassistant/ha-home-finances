# Monthly Budget

A monthly budget overview for a household. It splits shared expenses fairly by income.
No history. The budget is edited when things change.

## People

- A budget person is linked to one HA person entity.
- Any number of people, at least one.
- Admins add and remove people.
- If the HA person is deleted, the budget person and its data stay. The panel marks the person as missing. An admin can delete them.
- Removing a budget person also removes their income and solo expenses.
- A HA user is linked to a budget person through the user of the HA person entity.

## Items

Three item types:

| Type | Belongs to |
|---|---|
| Income | one person |
| Solo expense | one person |
| Shared expense | no person |

Fields of every item:

- name (required)
- amount (required, > 0, 2 decimals)
- divider (required)
- category (required on create; an item whose category was deleted can stay without one)
- note (optional)

The type of an item cannot be changed after creation.

## Dividers

Amounts are converted to a monthly amount.

| Divider | Monthly amount |
|---|---|
| weekly | amount × 52 / 12 |
| monthly | amount |
| bi-monthly | amount / 2 |
| quarterly | amount / 3 |
| half-yearly | amount / 6 |
| yearly | amount / 12 |

Bi-monthly means once every two months.

## Categories

- One category list, used by income and expenses.
- Admins manage categories.
- A built-in category with the fixed id `savings` exists. It can be renamed, not deleted.
- Solo expenses in the `savings` category count as savings, not as solo spending.
- Deleting a category in use is allowed. Its items stay, without a category. The panel shows a confirm dialog with the number of affected items first.

## Settings

Admins manage these settings:

- **Rounding step**: amount ≥ 0. Weighted amounts are rounded up to the next multiple. 0 means no rounding.
- **Offset per person**: percentage. All offsets must add up to 0%. Offsets that push a percentage result below 0% or above 100% are rejected.
- Income changes are always allowed. If they push a percentage result outside 0% to 100%, the overview shows a warning.
- A person can only be removed when their offset is 0%.

## Calculation

All values are monthly amounts, per person unless noted.

1. **Monthly income** = sum of the person's income items
2. **Total monthly** = sum of all monthly incomes (household)
3. **Percentage** = monthly income / total monthly
4. **Percentage adjust** = offset of the person
5. **Percentage result** = percentage + percentage adjust
6. **Monthly shared spending** = sum of all shared expenses (household)
7. **Weighted monthly** = monthly shared spending × percentage result, rounded up to the rounding step
8. **Monthly solo spending** = solo expenses without the `savings` category
9. **Monthly savings** = solo expenses in the `savings` category
10. **Remaining** = monthly income − weighted monthly − monthly solo spending − monthly savings
11. **% income** = remaining / monthly income
12. **Buffer** = sum of all weighted monthly − monthly shared spending (household)

If total monthly is 0, shared spending is split equally and the panel shows a warning. Offsets are ignored in this case.

## Permissions

- The panel is visible to all HA users.
- Admins can edit everything.
- A user linked to a budget person can edit their own income and solo expenses, and all shared expenses.
- Items of other people are read only.
- A user not linked to a budget person can view, not edit.

## Panel

- Sidebar entry "Home Finances", icon `mdi:cash-multiple`, visible to all users.
- Tabs: Overview, Items, Setup. Setup is visible to admins only.
- Overview opens first. It shows the calculation rows with one column per person. Household rows span all columns.
  - Buffer is shown in its own card.
  - Negative remaining and % income are shown in red.
  - A notice is shown for equal split, or for a share outside 0% to 100%.
- Items has one card per person (income and solo expenses) and one card for shared expenses.
  - Columns: name, category, amount with divider, monthly amount, note.
  - Sorted by monthly amount, highest first.
  - Items the viewer may not edit have no buttons.
  - New items: person preselected from the card, admins can change it. Divider defaults to monthly. Category must be chosen.
- Setup has three cards:
  - People: name and picture from the HA person entity, add from a list of unused HA persons, remove with confirm dialog.
  - Settings: rounding step and one offset per person, live offset sum, one Save button.
  - Categories: item count per category, add, rename, delete with confirm dialog naming the affected items. The savings category has no delete button.

## Currency

The currency comes from the HA settings. Amounts use 2 decimals.

## Out of scope for now

- Sensors (defined later with dashboards)
- Statistics and charts per category
