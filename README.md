# Purrnia

The story-development vault for **Purrnia**, by Noa and Brut, and the source of the live Purrnia website.

This vault is persistent working memory for building the Purrnia world and its stories. It preserves the order in which ideas develop while also maintaining compact summaries of the current state of the world.

Start at [START HERE.md](START%20HERE.md).

## The website

The live site (iainreid.dev/purrnia) is published from this repository. Its files sit at the repository root: `index.html` (the project landing page, with the caretakers), `adventures.html` (the original homepage: the Adventures of Mr. & Mrs. Meow), `purrnia.php` (the complete world guide), `about.php` (the story page), `movies.php` (a private, key-gated movie shelf: it lists, plays, and accepts uploads into a `movies/` folder it manages on the server; the access key lives in `movies-key.txt` beside this repo and only its hash is in the page; `.user.ini` raises the upload limits for it), `purrnia-map-homepage.png` (the world map), and the caretaker portraits `agent-mow.webp` and `peanut-mow.jpg`, the character portraits `cactus.jpg`, `mr-meow.jpg`, `mrs-meow.jpg`, `angus.jpg`, `templeton.jpg`, `maya.jpg`, `garro.jpg`, `tony.jpg`, and `brappie.jpg`, and the `group-scene.jpg` gathering picture. The playable game is intentionally not included yet.

Publishing runs through the key-gated deployer on the host (deploy-purrnia.php), which fetches exactly the files on its allowlist from this repo's `main` branch into the site directory. The allowlist currently holds the nineteen files named above. Keep those filenames at the root, unchanged, or publishing breaks; to publish a new file, add it to the deployer's allowlist first.

Image cache-busting: the landing page references its images with a version query (`cactus.jpg?v=2`). Whenever you replace an image file, bump its `?v=` number in index.html in the same commit, so phones and browsers always fetch the new image instead of a cached copy.

History: the vault was scaffolded in the Purrnia-Mow repository on 2026-12-02 and merged into this repo the same night, at the authors' direction, so the world-building and the website live in one place.
