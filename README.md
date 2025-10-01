# Simio Table and State Helpers

This helper module provides utility functions for interacting with **Simio Table Properties** and **Simio States** inside **Python Scripted Steps**. It makes it easier to move data between Simio and Python (`pandas`) and to read or write state values during simulation execution.

---

## ✨ Features

- **Table Helpers**
  - `get_dataframe_from_table` – Convert a Simio table into a pandas DataFrame.
  - `write_dataframe_to_output_table` – Write a pandas DataFrame into a Simio output table.

- **State Helpers**
  - `read_state` – Read the value of a named Simio state.
  - `write_state` – Write a value to a named Simio state.

---

## 📂 Installation / Setup

1. Open **Simio**.
2. Navigate to:  
   **Definitions → Steps → Scripted Steps**
3. Open a scripted step. In the IDE, you’ll see a **file explorer** panel.
4. Copy `helper.py` into the folder shown in the IDE file explorer.  
   This makes the helper module available to all scripted steps in your project.
5. Import the helper into your scripted step code:

   ```python
   import helper
   ```

---

## 🚀 Usage Examples

### Reading a Simio Table
```python
df = helper.get_dataframe_from_table(
    table_property_name="InputTable",
    column_names=["ColumnA", "ColumnB"],
    context=context,
    propertyReaders=propertyReaders,
    trace_all=True
)
```

### Writing a DataFrame to an Output Table
```python
helper.write_dataframe_to_output_table(
    df,
    table_property_name="OutputTable",
    propertyReaders=propertyReaders,
    context=context
)
```

### Reading and Writing States
```python
# Read a state
current_value = helper.read_state("MyState", context, propertyReaders)

# Write a new value
helper.write_state("MyState", "NewValue", context, propertyReaders)
```

---

## 📝 Notes

- This helper is designed to run **inside Simio’s Python Scripted Steps**.
- Requires the **Simio Desktop API** (`SimioAPI` and `SimioAPI.Extensions`).
- Tracing is built-in for easier debugging in Simio’s Output window.

---

## 🔧 Quick Start Template

Here’s a minimal scripted step example showing how to use the helper:

```python
import helper

def Execute(context, propertyReaders):
    # Read a table into pandas
    df = helper.get_dataframe_from_table("InputTable", ["ColumnA"], context, propertyReaders)

    # Modify the DataFrame in Python
    if df is not None:
        df["ColumnA"] = df["ColumnA"].str.upper()

        # Write it back to an output table
        helper.write_dataframe_to_output_table(df, "OutputTable", propertyReaders, context)

    # Work with states
    current_value = helper.read_state("MyState", context, propertyReaders)
    helper.write_state("MyState", f"Updated: {current_value}", context, propertyReaders)

    return True
```

---

Happy modeling!
