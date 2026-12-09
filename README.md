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

### variants
The theme comes in six variants: three light and three dark. To pick one, set
`variant` under `mahoushoujo` in the `config` section of your `.hyper.js`:

```js
config: {
  mahoushoujo: {
    variant: 'starlit-indigo',
  },
}
```

#### light

| variant | background | description |
| --- | --- | --- |
| `light` | `#ffffff` | The original light theme. This is the default. |
| `sakura-morning` | `#fff4f8` | A warm pink background. The original colors, deepened so they're easier to read. |
| `lavender-dream` | `#f5f2ff` | A pale lavender background with a deep indigo foreground, leaning toward blue and violet. |

#### dark

| variant | background | description |
| --- | --- | --- |
| `midnight-plum` | `#241b2f` | A deep plum background. The light theme's saturated colors become the everyday colors, and its pastels become the bright ones. |
| `starlit-indigo` | `#1c1b3a` | A deep indigo background with the light theme's pastels kept as the everyday colors. |
| `neon-transformation` | `#141016` | A near-black background with saturated, glowing colors. |
