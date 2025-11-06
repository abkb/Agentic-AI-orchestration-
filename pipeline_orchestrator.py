# This script orchestrates the sequential execution of the data pipeline agents.
# Running this single file executes the Categorization Agent first, followed by the Filter Agent.

import os
import sys

# --- Agent Imports ---
# NOTE: It is assumed that categorization logic is in a file named
# 'sum_cat_module.py' and defines a function named 'run_categorization_and_save'.

try:
    # 1. Import the Categorization Agent's core execution function.
    from art_cat_module import run_categorization_and_save

    # 2. Import the Filter Agent's core execution function and file path constants.
    from article_filter_agent import filter_articles_agent, CATEGORIZATION_INPUT_FILE, FILTER_OUTPUT_FILE
except ImportError as e:
    print(f"Error: Could not import necessary modules. Check file names and structure.", file=sys.stderr)
    print(f"Details: {e}")
    sys.exit(1)


def main_pipeline():
    """
    Executes the entire data pipeline in two sequential steps:
    1. Runs the Categorization Agent (generates the first Excel file).
    2. Runs the Filter Agent (reads the first Excel file and generates the second Excel file).
    """
    print("=====================================================================")
    print("STARTING PIPELINE ORCHESTRATOR")
    print("=====================================================================")
    
    # --- Step 1: Run Categorization Agent ---
    # The output path is defined by the constant imported from the filter agent.
    categorization_output_file = CATEGORIZATION_INPUT_FILE 
    
    print(f"\n--- 1. Executing Categorization Agent (Output: {categorization_output_file}) ---")
    
    # This call runs the logic to fetch articles, categorize them, and save the Excel file.
    categorization_success = run_categorization_and_save(categorization_output_file)
    
    if not categorization_success:
        print("\nPIPELINE ABORTED: Categorization failed or produced no articles.")
        return

    # --- Step 2: Run Filter Agent ---
    print(f"\n--- 2. Executing Article Filter Agent (Output: {FILTER_OUTPUT_FILE}) ---")
    
    # The filter agent uses the file generated in Step 1 as its input.
    filter_success = filter_articles_agent(
        input_file_path=categorization_output_file, # Uses the output from Step 1
        output_file_path=FILTER_OUTPUT_FILE        # Creates the final filtered Excel
    )

    # --- Final Reporting ---
    if not filter_success:
        print("\nPIPELINE COMPLETED WITH WARNINGS: Filtering step failed or found no matching articles.")
    else:
        print("\n=====================================================================")
        print(f"PIPELINE SUCCESS: Two Excel files generated.")
        print(f"  - Categorized Articles: '{CATEGORIZATION_INPUT_FILE}'")
        print(f"  - Filtered Articles:    '{FILTER_OUTPUT_FILE}'")
        print("=====================================================================")


if __name__ == "__main__":
    main_pipeline()
