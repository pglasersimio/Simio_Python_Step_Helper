"""
Simio Table and State Helpers
-----------------------------

This module provides helper functions for interacting with Simio Table Properties and States
inside Python Scripted Steps.

Functions Included:
- get_dataframe_from_table: Converts a Simio table into a pandas DataFrame.
- write_dataframe_to_output_table: Writes a pandas DataFrame into a Simio output table.
- read_state: Reads the value of a named Simio state.
- write_state: Writes a value to a named Simio state.

Usage Context:
--------------
This script is designed for use inside Simio's Python Scripted Steps and is compatible
with the Simio Desktop API.
"""

from SimioAPI import *
from SimioAPI.Extensions import *
import pandas as pd


def get_dataframe_from_table(table_property_name, column_names, context, propertyReaders, trace_all=False) -> pd.DataFrame:
    """
    Read a Simio table into a pandas DataFrame.
    """
    try:
        # Obtain a reference to the Simio table via the property reader
        tableReference = ITableReferencePropertyReader(
            propertyReaders.GetProperty(table_property_name)
        ).GetTableReference(context)
    except Exception as e:
        context.ExecutionInformation.TraceInformation(
            f"[ERROR] Could not find table reference '{table_property_name}': {e}"
        )
        return None

    # Get the total number of rows from the table
    rowCount = tableReference.GetCount(context)
    context.ExecutionInformation.TraceInformation(
        f"[INFO] Reading {rowCount} rows from '{table_property_name}'"
    )

    # Initialize a container to hold all table rows
    tableData = []

    # Loop over each row index to fetch table data
    for row_num in range(rowCount):
        # Retrieve the row object for the current index
        row = tableReference.GetRow(row_num, context)
        # Temporary list to store column values for this row
        rowData = []

        for col in column_names:
            try:
                # Get the string value from the current column
                val = row.Properties.GetProperty(col).GetStringValue(context)
            except Exception as e:
                val = None
                context.ExecutionInformation.TraceInformation(
                    f"[WARN] Could not read column '{col}' in row {row_num}: {e}"
                )
            rowData.append(val)

        if trace_all:
            # Format the row data as a comma-separated string for tracing
            traceStr = ', '.join(str(val) for val in rowData)
            context.ExecutionInformation.TraceInformation(
                f"{table_property_name} Row {row_num + 1}: {traceStr}"
            )

        # Append the parsed row data to our master list
        tableData.append(rowData)

    # Convert the list of rows to a pandas DataFrame
    df = pd.DataFrame(tableData, columns=column_names)

    context.ExecutionInformation.TraceInformation(
        f"[SUCCESS] DataFrame from '{table_property_name}' has shape {df.shape}"
    )

    return df


def write_dataframe_to_output_table(df: pd.DataFrame, table_property_name: str, propertyReaders, context, trace_enabled=True) -> None:
    """
    Write a pandas DataFrame to a Simio output table.
    """
    try:
        # Obtain a writable reference to the output table
        output_table = ITableReferencePropertyReader(
            propertyReaders.GetProperty(table_property_name)
        ).GetTableReference(context)

        for i, df_row in df.iterrows():
            # Insert a new row into the Simio output table
            new_row = output_table.AddRow(context)

            if trace_enabled:
                # Optional: trace current row count for tracking
                rowcount = output_table.GetCount(context)
                context.ExecutionInformation.TraceInformation(
                    f"[TRACE] Writing row {rowcount}"
                )

            for col in df.columns:
                try:
                    # Extract the value for this column from the DataFrame row
                    val = df_row[col]
                    if isinstance(val, str):
                        # If it's a string, cast the state and assign the value
                        IStringState(new_row.States[col]).Value = val
                    elif isinstance(val, (int, float, bool)):
                        # Otherwise, assign it directly to the state
                        new_row.States[col].StateValue = val
                    else:
                        raise TypeError(f"Unsupported type {type(val)} for column '{col}'")
                except Exception as e:
                    if trace_enabled:
                        context.ExecutionInformation.TraceInformation(
                            f"[ERROR] Could not write column '{col}': {e}"
                        )

        if trace_enabled:
            context.ExecutionInformation.TraceInformation(
                f"[SUCCESS] Wrote {len(df)} rows to output table '{table_property_name}'"
            )

    except Exception as e:
        context.ExecutionInformation.TraceInformation(
            f"[FATAL] Could not access or write to table '{table_property_name}': {e}"
        )


def read_state(state_name: str, context, propertyReaders) -> str:
    """
    Read the value of a named Simio string state.
    """
    try:
        # Retrieve the state property by name
        state_prop = IStateProperty(propertyReaders.GetProperty(state_name))
        # Cast the generic state to IStringState
        state = IStringState(state_prop.GetState(context))
        # Fetch the current string value from the state
        value = state.Value
        context.ExecutionInformation.TraceInformation(
            f"[READ] State '{state_name}' has value: {value}"
        )
        return value
    except Exception as e:
        context.ExecutionInformation.TraceInformation(
            f"[ERROR] Failed to read state '{state_name}': {e}"
        )
        return None


def write_state(state_name: str, value, context, propertyReaders) -> None:
    """
    Write a value to a named Simio state.
    """
    try:
        # Retrieve the state property by name
        state_prop = IStateProperty(propertyReaders.GetProperty(state_name))
        # Get the untyped (generic) state reference
        raw_state = state_prop.GetState(context)

        if isinstance(value, str):
            # Cast the state to IStringState to support string assignment
            state = IStringState(raw_state)
            state.Value = value
            dtype = "String"
        else:
            # For non-strings, write the value directly
            raw_state.Value = value
            dtype = type(value).__name__

        context.ExecutionInformation.TraceInformation(
            f"[WRITE] State '{state_name}' set to ({dtype}): {value}"
        )

    except Exception as ex:
        context.ExecutionInformation.TraceInformation(
            f"[ERROR] Failed to write state '{state_name}': {ex}"
        )

def process_state_observation_log(context):
    """
    Reads the StateObservationLog from the current model run and converts it
    into a pandas DataFrame.

    Returns:
        pd.DataFrame containing the observation log.
    """

    try:
        observation_log = context.Element.Logs.StateObservationLog
    except Exception as e:
        context.ExecutionInformation.TraceInformation(
            f"[ERROR] Could not access StateObservationLog: {e}"
        )
        return pd.DataFrame()

    log_count = observation_log.Count
    context.ExecutionInformation.TraceInformation(
        f"[INFO] Reading {log_count} state observation records"
    )

    rows = []

    for i in range(log_count):
        try:
            rec = observation_log[i]

            row = {
                "TimeStamp": rec.TimeStamp,                 # datetime
                "StateName": rec.StateName,                 # string
                "ObjectName": rec.ObjectName,               # string
                "Value": rec.Value,                         # double
                "Derivative": rec.Derivative,               # double
                "Acceleration": rec.Acceleration,           # double (from API docs)
                "Units": rec.Units,                         # unit name string
                "StatePath": rec.StatePath,                 # full state path
            }

            rows.append(row)

        except Exception as e:
            context.ExecutionInformation.TraceInformation(
                f"[WARN] Failed to read record {i}: {e}"
            )

    df = pd.DataFrame(rows)

    context.ExecutionInformation.TraceInformation(
        f"[SUCCESS] Processed StateObservationLog into DataFrame with shape {df.shape}"
    )

    return df
