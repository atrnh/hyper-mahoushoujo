![colors](screenshots/themecolors.png)

# hyper-mahoushoujo
A bright, energetic theme, in light and dark, for [Hyper.app](https://hyper.is), inspired
by magical girls ✨

![screenshot](screenshots/hyperterm.png)

![vim](screenshots/vim.png)

### installation
In your `.hyper.js`, add the package name to your plugins array:

```js
plugins: [
  'hyper-mahoushoujo',
]
```

### dark variants
Three dark variants come with the theme. To use one, set `variant` under
`mahoushoujo` in the `config` section of your `.hyper.js`:

```js
config: {
  mahoushoujo: {
    variant: 'starlit-indigo',
  },
}
```

| variant | background | description |
| --- | --- | --- |
| `light` | `#ffffff` | The original light theme. This is the default. |
| `midnight-plum` | `#241b2f` | A deep plum background. The light theme's saturated colors become the everyday colors, and its pastels become the bright ones. |
| `starlit-indigo` | `#1c1b3a` | A deep indigo background with the light theme's pastels kept as the everyday colors. |
| `neon-transformation` | `#141016` | A near-black background with saturated, glowing colors. |
