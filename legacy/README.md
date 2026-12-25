# VELOCE • World Sprint

Open Veloce.html in a current browser with WebGL 2 and hardware acceleration. The standalone file works offline. On touch devices, use landscape orientation for a wider view.

## Driving

The entire grid waits until you press W, Up or Gas. Steer with A/D or Left/Right. S or Down brakes. The driver controls cornering. Space applies the handbrake, C cycles chase, driver, wide, bumper and scenic cameras, R restarts, and Escape pauses. Use 1 for chase, 2 for cockpit, 3 for wide, 4 for bumper or 5 for scenic. Press H to hide or restore the HUD. Pausing restores the HUD. The camera button shows the current view and cycles when clicked. Hold B for the rear view. Hold Q or E to look left or right. Rear and side mirrors display live views of the course behind the car. Use landscape orientation to see all three mirrors at once. Use Choose course in the pause menu to return to the garage. Touch controls appear on touchscreens.

The scenic camera descends near overhead signs and covered stretches. Coastal water reflects the live scene at reduced resolution every three to six frames. Boat wakes move with their hulls.

In Tokyo press V or click the rain button to toggle the shower. The road stays wet after the rain stops. The wipers run automatically and park in the tunnel.

Tokyo headlamps illuminate nearby bodywork. Wet pavement picks up each car’s rear lamp color and responds to braking. Water on the player car changes the clearcoat and glass highlights.

Open Garage on the course screen. Drag to orbit the car or use Turn around. Choose race uses the current configuration. Each model has independent settings saved in the browser when local storage is available. Reference applies the silver or white-and-carbon finish inspired by the supplied design sheets. Reset car restores the red or black defaults. Either choice replaces the current model’s customizations. The final square color picker in each swatch row supports custom colors.

Luce starts in red with a 518 hp twin-turbo flat six. Vortice starts in black with a 702 hp naturally aspirated V10. Wing, rim, livery and finish options are cosmetic.

## Courses

- Amalfi, 2.4 km. Look for the striped cathedral and bell tower after the viaduct. Gulls circle the rocky headlands. Golden-hour cliff bends, an open-sided rock gallery, hillside villas, cypress groves and a stone viaduct.
- Tel Aviv, 3 km. The Dan Tel Aviv façade appears on the right around 300 m. Look toward the Azrieli Center from the park around 1.55 km. Sunset promenade, White City apartments, marina, seafront park and beach with lifeguard stations. A sandstone headland rises beyond the finish.
- Tokyo, 3.6 km. On the bay crossing, Fuji TV is on the left and Tokyo Skytree on the right. Look for the orange lattice of Tokyo Tower behind the waterfront studios. Wet expressway, elevated trains, flyovers, illuminated cable-stayed bridge and harbour tunnel.

Walkers and boats animate while the grid waits for you to accelerate. Buildings are stylized 3D interpretations with compressed distances and scales. Routes are fictional and inspired by their locations. The cars are original 3D interpretations of the two supplied four-view designs. The driver view uses a three-dimensional dashboard, steering assembly, seats, pillars, roof, door panels, and three mirrors. Each mirror has its own camera. The center mirror updates every frame. The side mirrors alternate updates after camera changes to reduce GPU load. The dashboard screen uses a dynamic canvas texture for the gauges. The scenery combines textured architecture, layered alpha-masked foliage, folded palm fronds, three-dimensional rock faces and 3D districts with tiled facade textures. The sky and water use imagery from panoramas. Buildings, hills and islands are fixed in world space.

## Build

Use Node 22 or newer. Run npm install and npm run build in the source directory. Run npm test for a graphics-free chassis simulation on each course.

## Credits

Adapted from Leonxlnx/Strada, https://github.com/Leonxlnx/Strada, under the MIT license. See LICENSE. The physics and powertrain use chassis.js, ride.js, thermals.js and vehicle parameters from motor.js. The instrument display adapts cockpit-dials.js and instrument-type.js. Adaptive rendering uses driving-resolution.js and pacing.js. Cockpit grain, shift paddle movement, rear camera, steering motion, paint weathering and highlight processing use or adapt cockpit-grain.js, cockpit-dials.js, cockpit.js, patina.js and optics.js. Rainfall uses Strada weather.js. The windshield adapts cockpit-weather.js and the drain and stud physics adapt road-detail.js. Three.js and Three.js addons are distributed under THREE-LICENSE.txt. The menu artwork, panoramas, shop interior images and surface texture sheets are AI-generated.

## Rendering

The foundation is a port of Renderer from Strada commit 2b7710444ad44028f7c896d8e9ce86f0b7cb0c6a. renderer.js retains its camera, render targets, reflection scheduling, planar reflections, shadow cache integration and postprocessing pipeline. The port supplies custom world chunks, car geometry, a cockpit and a conversion pass for Three.js materials. optics.js, air.js, fidelity.js, reconstruct.js, glance.js and sun-cache.js come directly from that revision. The original Strada course and artwork are excluded.

A hardware GPU is recommended. Software WebGL can be very slow. The race scenes use real-time geometry and photographic texture sheets. The menu backgrounds are pre-rendered illustrations.
