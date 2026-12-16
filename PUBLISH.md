# Publish the Prototype Lab

The site is ready to serve from the root of `main`. The suggested public repository is `ishmanashna/proto-lab-site`, matching the account used for The Gull and KACHUNK.

1. On GitHub, create a **public** repository called `proto-lab-site` under `ishmanashna`. Leave the README, `.gitignore`, and license options unchecked so the repository starts empty.
2. In PowerShell, attach the remote and push the local `main` branch.

   ```powershell
   Set-Location 'C:\Users\jordi\Desktop\gamestudio\proto-lab-site'
   git remote add origin https://github.com/ishmanashna/proto-lab-site.git
   git push -u origin main
   ```

3. In the repository, open **Settings → Pages**. Under **Build and deployment**, set **Source** to **Deploy from a branch**, choose **main** and **/(root)**, and click **Save**. [GitHub Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
4. Wait for **pages build and deployment** to finish in **Actions**. Open [https://ishmanashna.github.io/proto-lab-site/](https://ishmanashna.github.io/proto-lab-site/), then click a game and check that it opens and responds to input. Copy the game’s address to share it directly.

## Update the games

For shelf, order, or copy changes only, run python refresh.py --index-only. This does not rebuild or recapture any game.

Run from the site folder. The default lab checkout is the sibling `proto-burn` folder. Use `--lab PATH` if it moves. Edit `games.json` to change titles, pitches, genres, or order. The default headliner is selected in render_index. Visitors can shuffle to any other game without leaving the catalog. Set a game’s group to place it on a shelf. Edit groups.json to set a shelf’s order, navigation anchor, and intro. Unlisted named shelves are picked up automatically.

```powershell
python refresh.py
```

To refresh the pictures from the latest builds too, use `python refresh.py --shots`. This uses one Chromium browser with one game open at a time. If the screenshot tools are missing, install them once with `python -m pip install Pillow playwright` and `python -m playwright install chromium`. A refresh that keeps the existing pictures uses only Python’s standard library.

After setting up the remote, open `index.html` and check the updated cards and games. Commit and push the refresh with these commands.

```powershell
git add games.json groups.json index.html games shots licenses
git commit -m "Refresh the lab gallery"
git push
```

GitHub Pages redeploys when `main` changes. For the live smoke check, open the gallery from its project URL on desktop and phone and follow each updated link.
