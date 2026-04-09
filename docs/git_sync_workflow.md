# Git Sync Workflow

This workflow keeps local code and AutoDL code in sync while leaving datasets and experiment outputs on AutoDL.

## 1. One-time local setup

If the repository has not been initialized yet:

```bash
cd d:\Z\graduation_yolo
git init
git add .
git commit -m "init graduation yolo project"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

If the repository already exists, only make sure `origin` is configured correctly:

```bash
cd d:\Z\graduation_yolo
git remote -v
```

## 2. Daily local workflow

After making code changes locally:

```bash
cd d:\Z\graduation_yolo
git add .
git commit -m "describe your change"
git push
```

## 3. First-time AutoDL setup

If AutoDL does not have the repo yet:

```bash
cd /root/autodl-tmp
git clone <your-repo-url> graduation_yolo
```

If AutoDL already has the repo:

```bash
cd /root/autodl-tmp/graduation_yolo
git pull
```

## 4. Recommended data layout on AutoDL

Keep datasets outside Git:

```text
/root/autodl-tmp/graduation_yolo
/root/autodl-tmp/data/yolo_format
```

## 5. Before each training run on AutoDL

```bash
cd /root/autodl-tmp/graduation_yolo
git pull
```

Then run the training script you need.

## 6. If `git pull` fails on AutoDL

Usually this means the server repo has local code edits.

Check status:

```bash
cd /root/autodl-tmp/graduation_yolo
git status
```

If the changed files are only generated artifacts, `.gitignore` should prevent them from being tracked.
If you manually changed code on AutoDL, decide whether to keep it, commit it, or remove it before pulling.
