# Migrate Favourite Images from Nextcloud to Immich

- Copy `.env.example` to `.env` and enter your credentials.
- Run `./download.py` to download all favourite files from your Nextcloud into the folder specified in `.env`.
  Folders are skipped automatically, but you have to manually sort out all non-image files yourself.
- Run `./upload.py` to upload the files to Immich and then mark them as favourites.
  If they already exist in Immich, they will be also marked.
