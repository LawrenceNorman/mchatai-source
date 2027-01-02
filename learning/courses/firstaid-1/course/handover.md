# Handover from leg 2 (units 1 to 9 written, clean) to leg 3
Notes are under 40 lines. The step table after them is kept on request: keep its rows and append yours.
- People: Joanna Reyes, husband Sam, daughter Pia (8), her father Luis (72, takes a blood thinner), Mrs. Odell across the street, her grandson Theo (12), Pia's friend Nico (nut allergy, own injector). 14 Sorrel Street, yellow house, Quillan Falls. Year 2027, one month a unit.
- Done: Jan Mrs. Odell slips on ice (911, not moved). Feb cushion practice, AED at library, Red Cross class booked. Mar Pia's grape. Apr Sam's thumb, Luis's nose. May Luis has stroke signs in the garden (seen 10:12, began about 10:10), home a week later. Jun Nico at the picnic, fine by evening. Jul Theo's first seizure on the porch, 2 min 10 s, ambulance. Aug Sam's forearm on the grill. Sep heat wave, Mrs. Odell, walking again after her fall, heat exhaustion, better by evening.
- Voice: short plain sentences, "you", calm, no gore. Bold lead-ins in idea. Every unit has a "When to call". American spelling. Where bodies differ, both are given side by side.
- Unit 9's "next" says unit 10 is poison and overdose and "the number that answers day and night".
- Idea ids to need later: u01.scene u01.call u01.dispatcher u02.compressions u02.aed u03.five u04.press u05.stroke u05.heart u06.injector u07.protect u08.serious u08.power u09.hypothermia.
- Terms taken: consent, dispatcher, Good Samaritan law, cardiac arrest, compression, AED, hands-only CPR, airway, back blow, abdominal thrust, chest thrust, life-threatening bleeding, direct pressure, tourniquet, shock, F.A.S.T., BE-FAST, mini-stroke, heart attack, anaphylaxis, auto-injector, epinephrine, seizure, scald, heat exhaustion, heat stroke, hypothermia, frostbite.
- Source keys saved (reusable): g911-calling, g911-faq, mp-firstaid (911, Poison Control 1-800-222-1222), mp-cpr, mp-bleeding, rc-steps, mp-burns (has pot handles, 120°F, smoke inhaled), mp-electric, mp-hypo, and the others in book.json.
- Materials linked: parenting-1-u03, bio-1-u05, bio-1-u06, body-1-u07. Still to link: calm-1-u06, repair-1-u12 (alarms), cooking-1.
- Checker pitfalls: a procedure question needs `compute`, so use kind concept with wrongIdea. Gate trips on "before calling", "takes aspirin", "put ... in his mouth", "toothpaste ... burn" without a "not". A term used in an earlier unit needs allowEarly (also "next" lines). Every `shown` figure must be in the chapter, in a paragraph that names a year. Longest-option keys: 17 of 55, keep wrong options long. Quiz/idea `quote` breaks when you edit prose. 2,300 words max: aim prose 900.
- fetch.py --save works with a fragment of a sentence. PubMed: eutils efetch address; it answers 429 if hit fast. Red Cross learn-first-aid/anaphylaxis and allergic-reaction are gone (410); AHA, stroke.org, epilepsy.com refuse.
- Last leg: x.audioMinutes is not set. check_guide's one problem (index.json) is expected. README.md and the notes doc are not written.
- Left out for want of a source (keep out unless you fetch one): doctor after thrusts; loosening a tourniquet; phone on speaker; warming a fallen person; AHA depth/hand position; nothing by mouth and no aspirin for a stroke; what to say if nobody saw a stroke start (last known well); recognising an injector used by a passer-by.
- Left out by choice: how to give breaths; recovery position how-to (class); raising feet in shock; pain medicines and aftercare ointment for minor burns; pushing a person off a live wire with an object; salt-drink recipe and amounts; body heat and warm compresses for hypothermia (differs with the no-direct-heat line).
- Added habit "every": "month" (u06) and "day" (u08); the checker accepts them.
- Outline: unchanged. "Fire" and "plan and kit" are units 12 and 13.

## Steps of care so far
| Unit | Step | Source | Exact words | Year |
|---|---|---|---|---|
| 1 | Check the scene first, ask consent | rc-steps | "1 CHECK the scene for safety, form an initial impression, obtain consent, and use personal protective equipment (PPE)" | read 2027 |
| 1 | Unresponsive: shout-tap-shout | rc-steps | "2 If the person appears unresponsive, CHECK for responsiveness, breathing, life-threatening bleeding or other life-threatening conditions using shout-tap-shout" | read 2027 |
| 1 | Do not ask them to move if head/neck/spine suspected | rc-steps | "Note: Do not ask the person to move if you suspect a head, neck or spinal injury." | read 2027 |
| 1 | Call 911: collapse, no breathing, unresponsive | mp-firstaid | "Call 911 right away for life-threatening emergencies, such as when someone collapses, can't breathe, or is unresponsive." | read 2027 |
| 1 | Poison Help number | mp-firstaid | "If someone swallows something dangerous , call Poison Control at 1-800-222-1222." | read 2027 |
| 1 | Answer place, number, what happened | g911-calling | "When you call 911, be prepared to answer the call-taker's questions, which may include:" | 2023 |
| 1 | Stay on the line | g911-calling | "Do not hang up until the call-taker instructs you to do so." | 2023 |
| 1 | Call, text only if you cannot | g911-faq | "If you need emergency assistance, it is always best to call 911 if you can, and text if you can't." | read 2027 |
| 2 | Tap and shout, check breathing | mp-cpr | "Tap their shoulder and shout, "Are you okay?" Look to see if they are breathing normally." | read 2027 |
| 2 | Gasping is not normal | mp-cpr | "Gasping or gurgling is not normal breathing." | read 2027 |
| 2 | No pulse check (untrained) | mp-cpr-adult | "Unless you are a health professional, do not check for a pulse." | 2026 |
| 2 | Fetch a known AED | mp-cpr-adult | "If you know that an AED is available nearby, retrieve the AED even if you have to leave the person." | 2026 |
| 2 | Do not leave to search for one | mp-cpr-adult | "Do not leave the person to look for an AED if you do not know there is one nearby." | 2026 |
| 2 | Firm flat surface | rc-cpr | "Place the person on their back on a firm, flat surface" | read 2027 |
| 2 | Heel of hand, center | mp-cpr-adult | "Place the heel of one hand in the center of the person's chest -- right between the nipples." | 2026 |
| 2 | Depth (RC) | rc-cpr | "Compression depth: At least 2 inches" | read 2027 |
| 2 | Depth (MedlinePlus) | mp-cpr | "Push straight down, hard and fast to about 2 inches deep." | read 2027 |
| 2 | Pace | mp-cpr | "Go at a steady pace of about 100 to 120 pushes per minute." | read 2027 |
| 2 | Let chest rise | rc-cpr | "Allow chest to return to normal position after each compression" | read 2027 |
| 2 | Until help or normal breathing | mp-cpr | "Keep pushing until help arrives or the person starts breathing normally." | read 2027 |
| 2 | Swap every 2 minutes | mp-cpr-adult | "If two or more rescuers are available, then switch compressors every 2 minutes or after about 5 cycles of 30 compressions and 2 breaths to prevent rescuer fatigue." | 2026 |
| 2 | Recovery position | mp-cpr-adult | "If the person starts breathing again, place them in the recovery position." | 2026 |
| 2 | Untrained: hands-only, teen/adult | mp-cpr | "If you haven't had any CPR training, you can do hands-only CPR for a teen or adult whose heart has stopped beating." | read 2027 |
| 2 | 30 and 2 if trained | rc-cpr | "Continue giving sets of 30 chest compressions and 2 breaths." | read 2027 |
| 2 | Children need breaths | mp-cpr | "Hands-only CPR alone is not recommended for children." | read 2027 |
| 2 | Child depth one third | mp-cpr | "Push down about one-third the depth of the child's chest." | read 2027 |
| 2 | AED on, follow voice | mp-cpr | "Turn the AED on and follow the voice instructions." | read 2027 |
| 2 | Wipe chest dry | rc-aed | "If necessary, wipe the chest dry" | read 2027 |
| 2 | Pad 1 | rc-aed | "Place one pad on the upper right side of the chest" | read 2027 |
| 2 | Pad 2 | rc-aed | "Place the other pad on the lower left side of the chest, a few inches below the left armpit" | read 2027 |
| 2 | Pads would touch | rc-aed | "Note: If the pads may touch, place one pad in the middle of the chest and the other pad on the back, between the shoulder blades" | read 2027 |
| 2 | Child pads | mp-cpr | "If an AED has child pads, use them." | read 2027 |
| 2 | Nobody touching | rc-aed | "Make sure no one is touching the person" | read 2027 |
| 2 | Resume compressions | rc-aed | "After the AED delivers the shock, or if no shock is advised, immediately start CPR, beginning with compressions" | read 2027 |
| 3 | Forceful cough: no first aid | mp-choking | "Can you speak?" Do not perform first aid if the person is coughing forcefully and is able to speak." | 2026 |
| 3 | Total blockage signs | rc-choking | "If the airway is totally blocked, the person will not be able to speak, cry or cough." | read 2027 |
| 3 | 5 back blows, 5 thrusts (adult, child) | aha-2025 | "Out-of-hospital cardiac arrests caused by respiratory emergencies or asphyxia occur in more than 9% of adults and 39% of children in the U.S. [2] New guidance on choking recommends alternating five back blows followed by five abdominal thrusts for conscious children and adults, until the foreign object is expelled or the person becomes unresponsive." | 2025 |
| 3 | Back blows: stand behind | mp-choking | "Stand behind the person." | 2026 |
| 3 | Lean forward | mp-choking | "Lean the person forward until the chest is about parallel to the ground." | 2026 |
| 3 | Heel between shoulder blades | mp-choking | "Use the heel of your other hand to deliver a firm blow between the person's shoulder blades." | 2026 |
| 3 | Fist above navel | mp-choking | "Place your fist, thumb side in, just above the person's navel (belly button)." | 2026 |
| 3 | Inward and upward | mp-choking | "Make quick, upward and inward thrusts with your fist." | 2026 |
| 3 | Chest thrusts: pregnant or large | mp-choking | "In pregnant or obese people, chest thrusts should be done instead of abdominal thrusts." | 2026 |
| 3 | Fist on breastbone | mp-choking | "Place your fist on the MIDDLE of the breastbone between the nipples." | 2026 |
| 3 | Unresponsive: lower, CPR | rc-choking | "If the person becomes unresponsive, lower them to a firm, flat surface and begin CPR (starting with compressions) according to your level of training." | read 2027 |
| 3 | Remove object only if seen | rc-choking | "If seen, remove it using your finger." | read 2027 |
| 3 | Infant: 5 blows, 5 chest thrusts | aha-2025 | "For infants, rescuers should alternate between five back blows and five chest thrusts using the heel of one hand, until the foreign object is expelled or the infant becomes unresponsive." | 2025 |
| 3 | No abdominal thrusts for infants | aha-2025 | "Abdominal thrusts are not recommended for infants, due to the risk of injury." | 2025 |
| 3 | Alone: call 911 | rc-choking | "If you are choking and alone, call 9-1-1 using a landline or a GPS-enabled mobile phone." | read 2027 |
| 3 | Alone: thrusts on self | mp-choking | "You can also perform the maneuver on yourself ." | 2026 |
| 3 | Alone: over a chair | rc-choking | "Alternatively, bend over and press your abdomen against any firm object, such as the back of a chair or a railing." | read 2027 |
| 4 | Life-threatening signs | rc-bleeding | "Blood that is flowing continuously, or spurting, is a sign of life-threatening bleeding." | read 2027 |
| 4 | Half a soda can | rc-bleeding | "Blood volume equal to about half a soda can (less in a small child or infant)*" | read 2027 |
| 4 | Gloves / bag / own hand | rc-bleeding | "You can use latex-free disposable gloves, a plastic bag, or get them to use their own hand to put pressure on the wound." | read 2027 |
| 4 | Direct pressure | mp-bleeding | "Put pressure directly on an external wound with a sterile bandage, clean cloth, or even a piece of clothing." | 2025 |
| 4 | Firm flat surface | rc-bleeding | "Apply steady, firm pressure directly over wound." | read 2027 |
| 4 | Do not peek | mp-bleeding | "Do not peek to see if the bleeding has stopped." | 2025 |
| 4 | Soaked: another cloth on top | mp-bleeding | "Simply place another cloth over the first one." | 2025 |
| 4 | Soaked (RC, differs: do not stack several) | rc-bleeding | "Do not remove the original gauze pad and do not stack multiple gauze pads." | read 2027 |
| 4 | Leave stuck objects | mp-bleeding | "Do not remove an object such as a knife, stick, or arrow that is stuck in the body." | 2025 |
| 4 | Lay down | mp-bleeding | "Lay the person down." | 2025 |
| 4 | Shock: get emergency help | mp-bleeding | "If bleeding is severe, or if you think there is internal bleeding, or the person is in shock, get emergency help." | 2025 |
| 4 | Do not move with head/neck/back/leg injury | mp-bleeding | "If possible, do not move the person if there has been a head, neck, back, or leg injury, as doing so may make the injury worse." | 2025 |
| 4 | Tourniquet if trained (RC) | rc-bleeding | "Apply direct pressure and a tourniquet (if trained) for life-threatening bleeding on a limb." | read 2027 |
| 4 | Tourniquet placement | mp-bleeding | "The tourniquet should be applied to the limb 2 to 3 in (5 to 7.7 cm) above the bleeding wound." | 2025 |
| 4 | Tighten until bleeding stops | mp-bleeding | "Twist the stick until the bandage is tight enough to stop the bleeding and then secure it in place." | 2025 |
| 4 | Write the time | mp-bleeding | "If at all possible, always write down the time when the tourniquet was applied." | 2025 |
| 4 | Roller bandage over dressing | rc-bleeding | "Apply a roller bandage over the dressing and secure it firmly." | read 2027 |
| 4 | Nose: sit, pinch 10 min | mp-nose | "Sit down and gently squeeze the soft portion of the nose between your thumb and finger (so that the nostrils are closed) for a full 10 minutes." | 2025 |
| 4 | Nose: lean forward | mp-nose | "Lean forward to avoid swallowing the blood and breathe through your mouth." | 2025 |
| 4 | Nose: wait before checking | mp-nose | "Wait at least 10 minutes before checking if the bleeding has stopped." | 2025 |
| 4 | Nose: emergency after 20 min | mp-nose | "Bleeding does not stop after 20 minutes." | 2025 |
| 4 | Nose: head injury | mp-nose | "Nose bleeding occurs after a head injury." | 2025 |
| 4 | Nose: blood thinners | mp-nose | "You are taking medicines to prevent your blood from clotting (blood thinners)." | 2025 |
| 2 | Shoulders over hands, elbows locked | mp-cpr | "Position your shoulders above your hands, lock your elbows." | read 2027 |
| 2 | Two hands centered | rc-cpr | "Hand position: Two hands centered on the chest" | read 2027 |
| 3 | Have someone call | mp-choking | "Tell someone to call 911 or the local emergency number." | 2026 |
| 4 | Tourniquet from a kit | mp-bleeding | "If you have a first-aid kit that comes with a tourniquet, apply it to the limb." | 2025 |
| 4 | Above the joint if needed | mp-bleeding | "If needed, place the tourniquet above the joint, toward the torso." | 2025 |
| 5 | Call 911 even if unsure (heart) | nhlbi-heart | "Call 9-1-1 for emergency medical care, even if you are not sure that you're having a heart attack." | read 2027 |
| 5 | Do not drive (heart) | nhlbi-heart | "Do not drive to the hospital or let someone else drive you." | read 2027 |
| 5 | Dispatcher can advise | nhlbi-heart | "The 9-1-1 operator or emergency medical services (EMS) personnel can give you advice that can help prevent damage to your heart." | read 2027 |
| 5 | Rest comfortably | rc-heart | "Have them stop activity and rest in a comfortable position." | read 2027 |
| 5 | Sit, calm | mp-heart | "Have the person sit down, rest, and try to keep calm." | read 2027 |
| 5 | Loosen clothing | mp-heart | "Loosen any tight clothing." | read 2027 |
| 5 | Prescribed heart medicine | mp-heart | "Ask if the person takes any chest pain medicine, such as nitroglycerin for a known heart condition, and help them take it." | read 2027 |
| 5 | Aspirin conditions (no dose) | rc-heart | "If they are awake, can understand simple commands, and can chew or swallow and are allowed to have aspirin, assist them to take" | read 2027 |
| 5 | Aspirin named (heart) | nhlbi-heart | "Never delay calling 9-1-1, taking aspirin or doing anything else you think might help." | read 2027 |
| 5 | Cardiac arrest: CPR | mp-heart | "If the person is unconscious and unresponsive, and not breathing or does not have a pulse, call 911 or the local emergency number, then begin CPR" | read 2027 |
| 5 | F.A.S.T. face | ninds-stroke | "F - Face: Ask the person to smile." | read 2027 |
| 5 | F.A.S.T. arms | ninds-stroke | "A - Arms: Ask the person to raise both arms." | read 2027 |
| 5 | F.A.S.T. speech | ninds-stroke | "S - Speech: Ask the person to repeat a simple phrase." | read 2027 |
| 5 | Call 911 | ninds-stroke | "If you see any of these three signs, call 9-1-1 right away." | read 2027 |
| 5 | Note the time | ninds-stroke | "Pay attention and note the time when the person first starts showing symptoms." | read 2027 |
| 5 | Do not drive (stroke) | ninds-stroke | "A person having a stroke should not drive to the hospital themselves or have someone else drive them." | read 2027 |
| 5 | Balance, eyes | cc-befast | "Watch for a sudden loss of balance. / Look out for sudden vision loss or changes in one or both eyes" | 2025 |
| 5 | Speak slowly, reassure | rc-stroke | "Reassure them, speak slowly and acknowledge that help is coming." | read 2027 |
| 5 | Recovery position | rc-stroke | "Place the person in the recovery position if responsive but not fully awake, is drooling or has trouble swallowing." | read 2027 |
| 6 | Call 911 | mp-anaph | "Call 911 or the local emergency number immediately." | read 2027 |
| 6 | Calm | mp-anaph | "Calm and reassure the person." | read 2027 |
| 6 | Help with their medicine | mp-anaph | "If the person has emergency allergy medicine on hand, help them take or inject it." | read 2027 |
| 6 | Use immediately; nose spray | mp-anaph | "An epinephrine injector or intranasal epinephrine should be used immediately if it is available." | read 2027 |
| 6 | Outer thigh, through clothes | mp-epi | "Epinephrine should be injected only in the middle of the outer side of the thigh, and can be injected through clothing if necessary in an emergency." | read 2027 |
| 6 | Keep off needle end | mp-epi | "Do not put your thumb, fingers, or hand over the needle area of the automatic injection device." | read 2027 |
| 6 | Hold child leg | mp-epi | "For a young child who may move during the injection, hold their leg firmly in place and limit the child's movement before and during the injection." | read 2027 |
| 6 | Emergency care after | mp-epi | "Get emergency medical treatment immediately after you inject epinephrine." | read 2027 |
| 6 | Second dose (MedlinePlus) | mp-epi | "If your symptoms continue or return after the first injection, your doctor may tell you to use a second dose of epinephrine injection with a new injection device." | read 2027 |
| 6 | Second dose (NHS, differs) | nhs-anaph | "If your symptoms have not improved after 5 minutes, use a 2nd adrenaline auto-injector." | read 2027 |
| 6 | Lie flat, feet up, cover | mp-anaph | "Have the person lie flat, raise the person's feet about 12 inches (in) or 30 centimeters (cm), and cover the person with a coat or blanket." | read 2027 |
| 6 | Not that position if injured | mp-anaph | "Do not place the person in this position if a head, neck, back, or leg injury is suspected, if it causes discomfort, or if they are vomiting." | read 2027 |
| 6 | No pillow | mp-anaph | "Do not place a pillow under the person's head if they are having trouble breathing." | read 2027 |
| 6 | Sit up if struggling (NHS) | nhs-anaph | "Lie down – you can raise your legs, and if you're struggling to breathe, raise your shoulders or sit up slowly (if you're pregnant, lie on your left side)." | read 2027 |
| 6 | Do not stand or walk | nhs-anaph | "Do not stand or walk at any time, even if you feel better." | read 2027 |
| 6 | Nothing by mouth | mp-anaph | "Do not give the person anything by mouth if they are having trouble breathing." | read 2027 |
| 6 | Bee sting | mp-anaph | "scrape the stinger off the skin with something firm (such as a fingernail or plastic credit card). / Do not use tweezers." | read 2027 |
| 7 | Lay down, clear area | mp-seizure | "Lay the person on the ground in a safe area. Clear the area of furniture or other sharp objects." | read 2027 |
| 7 | Cushion head | mp-seizure | "Cushion the person's head." | read 2027 |
| 7 | Loosen clothing | mp-seizure | "Loosen tight clothing, especially around the neck." | read 2027 |
| 7 | Turn on side (MedlinePlus) | mp-seizure | "Turn the person on their side." | read 2027 |
| 7 | Turn after jerking stops (NHS) | nhs-seizure | "turn them on to their side after their convulsions stop" | 2023 |
| 7 | Stay | mp-seizure | "Stay with the person until they recover or until professional medical help arrives." | read 2027 |
| 7 | Look for ID | mp-seizure | "Look for a medical ID bracelet with seizure instructions." | read 2027 |
| 7 | No restraint | mp-seizure | "Do not restrain (try to hold down) the person." | read 2027 |
| 7 | Nothing between teeth | mp-seizure | "Do not place anything between the person's teeth during a seizure (including your fingers)." | read 2027 |
| 7 | Do not hold tongue | mp-seizure | "Do not attempt to hold the person's tongue." | read 2027 |
| 7 | Move only if in danger | mp-seizure | "Do not move the person unless they are in danger or near something hazardous." | read 2027 |
| 7 | Do not try to stop it | mp-seizure | "Do not try to make the person stop convulsing." | read 2027 |
| 7 | Nothing by mouth until alert | mp-seizure | "Do not give the person anything by mouth until the convulsions have stopped and the person is fully awake and alert." | read 2027 |
| 7 | CPR only after | mp-seizure | "Do not start CPR unless the seizure has clearly stopped and the person is not breathing or has no pulse." | read 2027 |
| 7 | Time it | nhs-seizure | "note the time the seizure starts and finishes" | 2023 |
| 7 | Call list | mp-seizure | "This is the first time the person has had a seizure / A seizure lasts more than 2 to 5 minutes / does not awaken or have normal behavior / Another seizure starts soon / in water / pregnant, injured, or has diabetes / does not have a medical ID bracelet / anything different" | read 2027 |
| 7 | Call list (NHS, differs) | nhs-seizure | "the seizure lasts more than 5 minutes, if you do not know how long their seizures usually last / longer than is usual for them / difficulty breathing after the seizure" | 2023 |
| 8 | Call 911 for serious; unsure = major | mp-burns | "If you are not sure, treat it as a major burn. Serious burns need medical care right away. / size of your palm or larger / chemicals or electricity / breathed in smoke" | read 2027 |
| 8 | Face, genitals, bottom | nhs-burns | "is on your face, genitals or bottom" | read 2027 |
| 8 | Cool (RC) | rc-burns | "Place the burn site under clean, cool, running water for 5-20 minutes to cool the burn and help relieve pain." | read 2027 |
| 8 | Cool (NHS) | nhs-burns | "Hold the burn or scald under cool running water for 20 minutes. Do this as soon as possible, within 3 hours of it happening." | read 2027 |
| 8 | Cool (MedlinePlus, minor) | mp-burns | "Keep the area under water for at least 5 to 30 minutes." | read 2027 |
| 8 | Severe: no cold water | mp-burns | "Do not place a severe burn in cold water. This can cause shock." | read 2027 |
| 8 | Large area chills | rc-burns | "When cooling a burn over a large area of the body, be alert for signs and symptoms of hypothermia" | read 2027 |
| 8 | Rings, clothing, stuck items | rc-burns | "Remove any clothing or jewelry at the burn site, unless it is stuck to the burned area." | read 2027 |
| 8 | Cover | mp-burns | "Cover the burned area with a dry sterile bandage (if available) or clean cloth." | read 2027 |
| 8 | Cling film | nhs-burns | "lay cling film over it if you can. Do not wrap the cling film around it." | read 2027 |
| 8 | No remedies | mp-burns | "Do not apply oil, butter, ice, medicines, cream, oil spray, or any household remedy to a severe burn." | read 2027 |
| 8 | Blisters | mp-burns | "Avoid breaking burn blisters." | read 2027 |
| 8 | Nothing by mouth | mp-burns | "Do not give the person anything by mouth if there is a severe burn." | read 2027 |
| 8 | Stop, drop, roll | mp-burns | "If someone is on fire, tell the person to stop, drop, and roll." | read 2027 |
| 8 | Electricity off | mp-electric | "If you can do so safely, turn off the electrical current. / Do not touch the person with your bare hands if the body is still touching the source of electricity." | read 2027 |
| 8 | Power lines | mp-electric | "Do not attempt to rescue a person near active high-voltage lines." | read 2027 |
| 8 | 911 for electricity | mp-electric | "Call 911 or the local emergency number, if a person has been injured by electricity." | read 2027 |
| 8 | Chemical: protect self | mp-chemburn | "Make sure that all rescuers have appropriate safety gear" | read 2027 |
| 8 | Chemical: brush, flush | rc-burns | "Brush off dry chemical powder or granules with gloved hands or a cloth. If a liquid, flush with water. / running water for at least 15 minutes." | read 2027 |
| 8 | Chemical: some not water | mp-chemburn | "unless the chemical exposure is to dry lime (calcium oxide, also called 'quick lime') or to elemental metals" | read 2027 |
| 8 | Chemical: no neutralizing | mp-chemburn | "Do not try to neutralize any chemical without consulting the poison control center or a health care provider." | read 2027 |
| 8 | Chemical cover (differ) | mp-chemburn / rc-burns | "Wrap the burned area with a dry sterile dressing (if possible) or clean cloth. / Leave the burn uncovered." | read 2027 |
| 9 | Heat exhaustion: cool | nws-heat | "Move person to a cooler environment, preferably a well air-conditioned room. / oosen clothing. Apply cool, wet cloths (the page prints the L apart) / Offer sips of water." | read 2027 |
| 9 | Lie down, feet up | mp-heat | "Have the person lie down in a cool place. Raise the person's feet about 12 inches (30 centimeters)." | read 2027 |
| 9 | Drink if alert | mp-heat | "If alert, give the person a beverage to sip (such as a sports drink)" | read 2027 |
| 9 | Nothing by mouth | mp-heat | "Do not give the person anything by mouth (not even salted drinks) if the person is vomiting or unconscious." | read 2027 |
| 9 | Seek care | nws-heat | "Seek immediate medical attention if the person vomits, symptoms worsen or last longer than 1 hour" | read 2027 |
| 9 | Heat stroke 911 | nws-heat | "Call 911 or get the victim to a hospital immediately. Heat stroke is a severe medical emergency." | read 2027 |
| 9 | Cool while waiting | rc-heatstroke | "Begin rapid cooling while waiting for EMS. / Immerse the person up to the neck in cold water for 15 minutes or until they are no longer confused." | read 2027 |
| 9 | Other cooling | rc-heatstroke | "If immersion is not possible, use a method such as: ice packs, ice sheets, cooling towels, cold shower" | read 2027 |
| 9 | No fluids (stroke) | nws-heat | "Do NOT give fluids." | read 2027 |
| 9 | Fever over 102 | mp-heat | "The person has a fever over 102°F (38.9°C)." | read 2027 |
| 9 | No fever medicine | mp-heat | "Do not give the person medicines that are used to treat fever" | read 2027 |
| 9 | Hypothermia 911 | mp-hypo | "Call 911 or the local emergency number anytime you suspect someone has hypothermia." | read 2027 |
| 9 | Indoors, blankets, dry | mp-hypo | "Take the person inside to room temperature and cover with warm blankets. / remove any wet or tight clothes and replace them with dry, loose clothing." | read 2027 |
| 9 | Move gently | mp-hypo | "Victims of severe hypothermia should be removed from the cold environment with as little exertion as possible." | read 2027 |
| 9 | Slowly | rc-hypo | "Rewarm the person slowly." | read 2027 |
| 9 | Warm drink if alert | rc-hypo | "Offer small sips of a warm, non-caffeinated liquid if alert and can swallow." | read 2027 |
| 9 | No alcohol | mp-hypo | "Do not give the person alcohol." | read 2027 |
| 9 | No direct heat (MedlinePlus) | mp-hypo | "Do not use direct heat (such as hot water, a heating pad, or a heat lamp) to warm the person." | read 2027 |
| 9 | Pads if far from care (RC, differs) | rc-hypo | "apply heating pads or hot water bottles filled with warm water to the body (if far from medical care). / Wrap heating pads or hot water bottles in thin, dry cloths" | read 2027 |
| 9 | Arrest: CPR | rc-hypo | "Be prepared to give CPR or compression-only CPR based on level of training ... if the person becomes unresponsive and is not breathing" | read 2027 |
| 9 | Frostbite: hypothermia first | mp-frost | "Look for signs of hypothermia and treat that condition first." | read 2027 |
| 9 | Dressings, go to care | mp-frost | "If you can get medical help quickly, it is best to wrap the damaged areas in sterile dressings." | read 2027 |
| 9 | No thaw if refreeze | mp-frost | "Thaw out a frostbitten area if it cannot be kept thawed. (listed under "do not")" | read 2027 |
| 9 | Soak (MedlinePlus) | mp-frost | "Soak the affected areas in warm (never hot) water -- for 15 to 30 minutes. / 104°F to 108°F" | read 2027 |
| 9 | Temperature (RC, differs twice) | rc-frost | "not be more than 99°F to 104°F (37°C to 40°C) / not be more than 100° F to 105° F (38° C to 40.5° C) / It should feel warm (about body temperature), not hot." | read 2027 |
| 9 | No rubbing | rc-frost | "Never rub a frostbitten area because it can cause additional damage to the tissue." | read 2027 |
| 9 | No dry heat | mp-frost | "Use direct dry heat (such as a radiator, campfire, heating pad, or hair dryer) to thaw the frostbitten areas. (listed under "do not")" | read 2027 |
| 9 | Wet clothes, jewelry | mp-frost | "Remove any tight jewelry and wet clothes." | read 2027 |
