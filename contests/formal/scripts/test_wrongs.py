import os
import glob
import subprocess
import sys

def test_problem(prob_dir):
    print(f"=== Testing {prob_dir} ===")
    sample_cases = sorted(glob.glob(os.path.join(prob_dir, "data", "sample", "*.in")))
    secret_cases = sorted(glob.glob(os.path.join(prob_dir, "data", "secret", "*.in")))
    all_cases = sample_cases + secret_cases
    print(f"Found {len(all_cases)} testcases ({len(sample_cases)} sample, {len(secret_cases)} secret).")

    wrong_files = sorted(glob.glob(os.path.join(prob_dir, "code", "wrong*.cpp")))
    for wf in wrong_files:
        exe_file = wf.replace(".cpp", ".exe")
        # compile
        res = subprocess.run(["g++", "-O2", wf, "-o", exe_file], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"Failed to compile {wf}: {res.stderr}")
            continue

        failed_cases = []
        passed_cases = []
        for case in all_cases:
            ans_file = case[:-3] + ".ans"
            with open(case, "rb") as f:
                inp = f.read()
            with open(ans_file, "r", encoding="utf-8", errors="ignore") as f:
                ans = f.read().strip().split()

            try:
                p = subprocess.run([exe_file], input=inp, capture_output=True, timeout=2)
                out = p.stdout.decode("utf-8", errors="ignore").strip().split()
                if p.returncode != 0 or out != ans:
                    failed_cases.append((os.path.basename(case), "WA" if p.returncode == 0 else f"RE({p.returncode})"))
                else:
                    passed_cases.append(os.path.basename(case))
            except subprocess.TimeoutExpired:
                failed_cases.append((os.path.basename(case), "TLE"))

        wf_name = os.path.basename(wf)
        if len(failed_cases) > 0:
            print(f"  [KILLED] {wf_name}: failed {len(failed_cases)}/{len(all_cases)} cases. First killed by {failed_cases[0]}")
        else:
            print(f"  [SURVIVED - NOT KILLED!] {wf_name}: PASSED ALL {len(all_cases)} CASES!")

if __name__ == "__main__":
    prob = sys.argv[1] if len(sys.argv) > 1 else "USTS-13A"
    test_problem(prob)
