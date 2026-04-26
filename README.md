ENGLISH VERSION BELOW

Interactive abstract VJ `DJ Keyboard Visualizer` built with Python and pygame.

Interaktivni abstraktni VJ `DJ Keyboard Visualizer`, narejen s Pythonom in pygame.


## Namestitev

Program sem zagnal na naslednji način:
1. Projekt sem odprl v `Microsoft Visual Studio`
2. V terminal sem vpisal `python main.py`


## Kontrole

- `W`, `A`, `S`, `D` ustvarijo besedilne objekte.
- Puščične tipke ustvarijo oblike.
- Drži tipko za ustvarjanje, da nastane tok objektov.
- `R` počisti sceno.
- `Esc` zapre program.
- `Settings` odpre ali zapre prekrivno ploščo.
- `Display: Fullscreen / Window` preklopi način prikaza.
- `Res: ...` preklaplja med nastavljenimi okenskimi ločljivostmi in preklopi v okenski način.

## Vezava Slike

1. Klikni `Settings`.
2. Klikni `Bind image`.
3. Pritisni tipko, na primer `Q`.
4. Izberi datoteko PNG/JPG.
5. Pritisni to tipko, da ustvariš sliko.
6. Klikni `Save settings`, da se vezava ohrani po ponovnem zagonu.

Shranjena vezava je videti tako:

```json
"q": {
  "type": "image",
  "value": "assets/images/my_picture.png"
}
```

## Shranjevanje Nastavitev

Klikni `Save settings` na plošči. To shrani trenutno konfiguracijo programa med delovanjem,
vključno z vrednostmi drsnikov in vezavami slik, v:

```text
config/settings.json
```

## Nastavitve Prikaza

Nastavitve okna so pod `window` v [settings.json](config/settings.json):

```json
"fullscreen": true,
"use_current_display_size": true,
"windowed_resolutions": [[1280, 720], [1600, 900], [1920, 1080]],
"current_windowed_resolution_index": 0
```

Če celozaslonski način na računalniku povzroča težave, nastavi `"fullscreen": false` in program znova zaženi.

## Urejevalnik Vezav

- `Bind text`: pritisni tipko, da vežeš besedilo glede na ime tipke.
- `Bind shape`: pritisni tipko, da vežeš trenutno izbrano obliko.
- `Bind image`: pritisni tipko, nato izberi datoteko PNG/JPG.
- `Delete bind`: pritisni tipko, da odstraniš vezavo te tipke.
- `Shape`: preklaplja obliko, ki jo uporabi `Bind shape`.
- `Bindings page`: preklaplja strani na trenutnem seznamu vezav.
- `Esc`: prekliče čakajoče dejanje vezave ali brisanja.

## Opombe

- Ta majhen program je bil testiran samo v sistemu Windows
- Vezane slike se podvojijo v assets/images
- Sistemski zvok ni implementiran, na voljo je samo zvok iz mikrofona
- Če zvok iz mikrofona ne deluje, preveri Settings -> Privacy -> Microphone




## Setup

I have ran this program the following way:
1. Opened the project in `Microsoft Visual Studio`
2. Wrote in the terminal `python main.py`


## Controls

- `W`, `A`, `S`, `D` spawn text objects.
- Arrow keys spawn shapes.
- Hold a spawn key to create a stream of objects.
- `R` clears the scene.
- `Esc` exits.
- `Settings` opens or closes the overlay panel.
- `Display: Fullscreen / Window` toggles display mode.
- `Res: ...` cycles configured windowed resolutions and switches to windowed mode.

## Bind An Image

1. Click `Settings`.
2. Click `Bind image`.
3. Press a key, for example `Q`.
4. Select a PNG/JPG file.
5. Press that key to spawn the image.
6. Click `Save settings` to keep the binding after restart.

The saved binding looks like:

```json
"q": {
  "type": "image",
  "value": "assets/images/my_picture.png"
}
```

## Save Settings

Click `Save settings` in the panel. This writes the current runtime config,
including slider values and image bindings, to:

```text
config/settings.json
```

## Display Settings

Window settings live under `window` in [settings.json](config/settings.json):

```json
"fullscreen": true,
"use_current_display_size": true,
"windowed_resolutions": [[1280, 720], [1600, 900], [1920, 1080]],
"current_windowed_resolution_index": 0
```

If fullscreen causes trouble on a machine, set `"fullscreen": false` and restart.

## Binding Editor

- `Bind text`: press a key to bind text based on the key name.
- `Bind shape`: press a key to bind the currently selected shape.
- `Bind image`: press a key, then select a PNG/JPG file.
- `Delete bind`: press a key to remove that key's binding.
- `Shape`: cycles the shape used by `Bind shape`.
- `Bindings page`: switches pages in the current bindings list.
- `Esc`: cancels a pending bind/delete action.

## Notes

- This little program was only tested on Windows
- Binded images are duplicated into assets/images
- System audio is not implemented, only from microphone
- If audio from the microphone is not working, check Settings -> Privacy -> Microphone
