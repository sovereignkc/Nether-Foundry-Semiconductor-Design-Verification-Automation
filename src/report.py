from pathlib import Path

import pandas as pd

from src.verify import verify_layout, visualize_violations


def batch_verify(input_dir="layouts", output_dir="reports"):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    results = []

    for path in sorted(input_dir.glob("*.gds")):
        result = verify_layout(path)

        result["total_violations"] = (
            result["width_violations"] + result["spacing_violations"]
        )

        results.append(result)
        visualize_violations(path)

        print(f"Verified: {path.name}")

    if not results:
        raise ValueError("No GDSII files found.")

    df = pd.DataFrame(results)

    df.to_csv(output_dir / "verification.csv", index=False)

    df.to_json(
        output_dir / "verification.json",
        orient="records",
        indent=4,
    )

    print("\n--- Verification Summary ---")
    print(df.to_string(index=False))

    print(f"\nLayouts processed: {len(df)}")
    print(f"Passed: {df['passed'].sum()}")
    print(f"Failed: {(~df['passed']).sum()}")
    print(f"Total violations: {df['total_violations'].sum()}")

    return df


if __name__ == "__main__":
    batch_verify()
