<!-- Made from learning/courses/photo-1/course.json by learning/courses/photo-1/tools/build.py. Do not edit. -->
# Unit 11 · Color, and leaving it out

**After this unit you can:**

- Say whether a light is warm or cool, and correct it or keep it on purpose
- Use one strong color to carry a picture
- Tell when a picture is better in black and white

**What this unit uses:** White light is a mixture (*Learning Physics*, Book 2, unit 26: Color); Multiplying by a factor (*Learning Math*, unit 1: proportion); Shape from side light, from unit 1.

## The problem

Your kitchen looks cozy. In the picture, it looks like the inside of an orange. Outdoors in the shade, your friend's face turns faintly blue.

The camera isn't lying. That light really was orange. Your eyes had quietly corrected it, as they always do. Now you have to decide: correct it, keep it, or do without color altogether.

## The example: the red door and the green hedge

Saturday, late afternoon. Number 14 Quill Street has a red front door, freshly painted, and beside it stands a clipped green hedge. An iron lamp hangs over the step. You can see that door from the far end of the street.

Ines takes it in color. Then, out of curiosity, she turns the picture to black and white. The door disappears.

## The idea

**Light has a color.** Lamps are warm, shade is cool, and the noon sun is in between. Warm means more orange, and cool means more blue. In the shade there is no sun on you, only blue sky, so shade is bluer than you think.

![The color of light, from orange to blue. The scale runs the unexpected way: the low numbers are the warm ones.](figures/11-f1.svg)

People put a number on it, called color temperature, with the letter K. It runs the way you don't expect: a *low* number is orange and a high one is blue. An ordinary warm bulb is around 2,700 K, and daylight is around 5,500 to 6,500 K.

**Correcting it.** The camera tries to undo the color of the light. That is **white balance**. It finds something that ought to be white, and multiplies each color until it is. It is often right. When it is wrong, there is a slider for warmth in the edit screen.

**Or keeping it.** Correct is not the same as good. A lamp-lit room *should* be a little orange. A snowy evening should be a little blue. Correct it when the color is about the lamp and not about the place. Faces are the test: people forgive orange walls, and they don't forgive green skin. When two lights of different colors land on one thing, no slider can fix both. Turn one of them off.

**One strong color.** Color is loud. A small patch of red pulls the eye across a whole picture. If the red is your subject, good. If it is a stranger's jacket, wait until the jacket has gone. One strong color on quiet ones is worth more than six strong ones.

**Leaving it out.** In black and white the eye has only light, dark, shape and roughness. If the picture is about color, keep it, and if it is about shape or a face, try it without. It also rescues a picture where two lamps have made a mess of the skin.

But watch for this: two colors that shout at each other can turn into the same gray. Green counts most, red counts about half as much, and blue hardly counts.

## Worked example

**The white cup.** Under the lamp on the step stands a white cup. In the picture it has these amounts of red, green and blue, out of 255: 240, 200 and 120. A white thing should have the same of each. The camera leaves green alone and multiplies the others.

```
red = 200 ÷ 240 = 0.83
blue = 200 ÷ 120 = 1.67
red after = 240 × 0.83 = 199
blue after = 120 × 1.67 = 200
```

Now the cup is 199, 200, 200: white, to any eye. The same two multipliers go over the whole picture. The iron lamp's glow on the wall loses its orange too. Ines looks at it, and puts half of the warmth back. It was evening, after all.

**Why the door vanished.** Here is the recipe, rounded, for turning a color into gray: three tenths of the red, six tenths of the green, one tenth of the blue. The door is 200, 60, 50. The hedge is 60, 130, 50.

```
door = 0.3 × 200 + 0.6 × 60 + 0.1 × 50 = 101
hedge = 0.3 × 60 + 0.6 × 130 + 0.1 × 50 = 101
```

The same gray. In color they are as different as two things can be. Without it they are one flat wall. This picture is *about* its color. It stays in color.

**And one that is better without.** On the step sits the owner's father, in a purple fleece, beside a yellow recycling box. His face is lined and the light comes from the side. In color you see the box, then the fleece, then him. She takes the color out. The box and the fleece turn into quiet grays. What is left is the face.

## Your turn

**With some help.** Put a white cup or a sheet of paper under a lamp, and take a picture.

- Is it white in the picture? Which way does it lean?
- Take it again by a window, away from the sun. Which way does it lean now?
- Open the first picture in your editor, and move the warmth slider until the cup is white. Then go halfway back. Which do you like?

**On your own.**

1. A white plate comes out as red 160, green 200, blue 250. Was the light warm or cool? What do you multiply blue by, to match the green?
2. Work out the gray of a yellow box: 230, 200, 40.
3. Work out the gray of a blue jacket: 40, 60, 180. Will it stand apart from the yellow box in black and white?
4. Your picture shows an old man's hands holding a rope, with an orange life jacket at the edge. Color, or not? Why?

## A photograph to look at

**[Night view of part of Santa Fe R.R. yard, Kansas City, Kansas](https://www.loc.gov/item/2017878101/)**, Jack Delano, 1943. Library of Congress, Prints & Photographs Division. No known restrictions on publication.

This is a rail yard at night, on color film, in 1943. The great cloud of steam is green, and the lamps in it are white and gold. Nobody corrected it. Now imagine it in black and white: you would still have the shapes, and you would lose the feeling that the air itself is glowing. The picture needs its color.

## Your photograph

**Once in color, once without.** Two photographs. One that is about a color. One that is about a face, a hand or a shape, and has no color in it.

1. Go for a walk and look only for color. Wait until one strong color sits among quiet ones.
2. Take it. Check that nothing else in the frame shouts.
3. Now look for side light on something with a shape: a stair, a hand, a tree.
4. Take that one too, and turn it to black and white in your editor.
5. Turn the first one to black and white as well, just to see. Then put it back.

**Check your own picture.** Look at it on the screen, as large as it goes.

- In the first, the color is the first thing you see
- In the second, you don't miss the color
- In the second, there is something truly dark and something truly bright
- White things look white, or lean the way you wanted

**You have it when:** You can say of each picture what would be lost the other way.

## Today

The people who design signs use the gray recipe every day. Dark red on dark green is hard to read for many people, and impossible for some, however different the two look to you. So a good designer turns the sign to gray first. If the words vanish, the colors change.

You can do the same to any chart you make for work: look at it once without its color.

## Where this comes from

- **[Color temperature](https://en.wikipedia.org/wiki/Color_temperature)** (Wikipedia, read December 2026). Which numbers are warm. “lower color temperatures (2700–3000 K) are called "warm colors" (yellowish)”
- **[Diffuse sky radiation](https://en.wikipedia.org/wiki/Diffuse_sky_radiation)** (Wikipedia, read December 2026). Why shade is blue. “blue light is more strongly scattered than the longer-wavelength lights, red or green.”
- **[Color balance](https://en.wikipedia.org/wiki/Color_balance)** (Wikipedia, read December 2026). What white balance is for. “An important goal of this adjustment is to render specific colors – particularly neutral colors like white or grey – correctly.”
- **[Grayscale](https://en.wikipedia.org/wiki/Grayscale)** (Wikipedia, read December 2026). The gray recipe before rounding. “Y′=0.299R′+0.587G′+0.114B′”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. At noon you step from bare sun into the shade of a house. How does the color of the light on your friend change?
   - **A.** It gets bluer, from the open sky
   - **B.** It gets more orange
   - **C.** It gets greener
   - **D.** It loses all its color
2. One lamp is marked 2,700 K and another 6,500 K. Which one gives the more orange light?
   - **A.** Both, since all lamps are warm
   - **B.** Neither, since K only measures brightness
   - **C.** The one marked 2,700 K
   - **D.** The one marked 6,500 K
3. White paper comes out as red 250, green 200, blue 100. You leave green alone. What do you multiply the red by, to make the paper white?
   - **A.** 0.5
   - **B.** 0.8
   - **C.** 1.25
   - **D.** 2
4. Use three tenths of the red, six tenths of the green and one tenth of the blue. What gray is a color of 100, 50, 100?
   - **A.** 50
   - **B.** 70
   - **C.** 83
   - **D.** 100
5. Which of these pictures loses the most in black and white?
   - **A.** A wrinkled face lit from the side
   - **B.** A single red kite in a gray sky
   - **C.** A spiral staircase seen from above
   - **D.** Footprints in fresh snow at sunrise

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Warm and cool light. *Review:* What is the free move in the dark? *Do:* Look at the light in each room at dusk, and name it.

**Day 2.** *New:* White balance: making white white. *Review:* Shaken or moving: how do you tell? *Do:* Photograph white paper under a lamp and by a window.

**Day 3.** *New:* Keep the color, or correct it? *Review:* Low K: orange or blue? *Do:* Correct one picture fully, then go halfway back.

**Day 4.** *New:* One strong color. And the gray recipe. *Review:* Which color counts most in gray? *Do:* Find two different colors that you think make the same gray. Test them.

**Day 5.** *New:* Nothing new: your photograph. *Review:* When do you take the color out? *Do:* Take the pictures of “Once in color, once without”.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of “Your turn”. *Do:* Look at the green steam. What if it were gray?

**Day 7.** *New:* Read the source line on the sky. *Review:* Check yourself, with the chapter closed. *Do:* Turn five old pictures to black and white. Keep one.

## Next

Ines now has more than four hundred pictures, and the warmth slider has given her a taste for sliders. That is dangerous. Unit 12 is about editing, and stopping.

## Answers

**Your turn.**

1. Cool: too much blue, too little red. 200 ÷ 250 = 0.8.
2. 0.3 × 230 + 0.6 × 200 + 0.1 × 40 = 193.
3. 0.3 × 40 + 0.6 × 60 + 0.1 × 180 = 66. Yes: 66 is dark, and the box's 193 is light.
4. Try it without. The picture is about the hands, and the orange pulls the eye to the edge. If the life jacket is the story, keep the color and bring the jacket fully into the frame.

**Check yourself.**

1. **A.** In the shade the light comes from the blue sky.
2. **C.** The scale runs backwards from what you would guess.
3. **B.** 200 ÷ 250 = 0.8.
4. **B.** 30 + 30 + 10 = 70.
5. **B.** The kite picture is about red. The others are about shape and shadow, and those stay.
