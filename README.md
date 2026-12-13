# FA26_CS567_FindAndFound


### HARDWARE THAT IT LEAST NEEDS:
-----------------------------------------
**PC** --	Alienware Aurora R8, Windows 11 

**GPU** --	NVIDIA GeForce RTX 2080 Ti

**Headset** --	Meta Quest 2 with both Touch controllers

**Connection** --	Tethered through Meta Quest Link (USB-C Link cable or Air Link)

**Play area** --	Clear floor space to walk around the virtual room.


### SOFTWARE:
-----------------------------------------
**Unity Editor 6000.4.1f1 (Unity 6)** -- Install through Unity Hub.

**Meta Quest Link app (Meta Horizon Link)** -- Must be the active OpenXR runtime on the PC.

**Blender** -- Only needed to edit the room models! Not to build or run.


### PACKAGES:
-----------------------------------------
- XR Interaction Toolkit
- XR Plug-in Management
- OpenXR plugin or Oculus XR plugin


**Package	Tested version**

**pandas**	3.0.5

**numpy**	2.5.3

**scipy**	1.18.1

**pingouin**	0.7.0


### BUILD STEPS:
-----------------------------------------
1.) Clone or download this Repository!

2.) Open it with Unity! Once done, add the project from disk, and open it within Unity (6000.4.1f1)
    This will take long to download! Be patient!
    
3.) Set up the Link! Install the Meta Quest link app and sign in if not down so already.
    Connect the Quest 2 with a Link cable (or Air Link) and turn on Link in the headset.
    
4.) Open the experiment scene! With the headset linked up, click Play! The room should appear in the headset!


**NOTES AND PROBLEMS:** After this and the VR is connected, the project is ready to go. One main problem is that the UI spawns
  underneath the floor. This can be fixed very easily! When the Unity project is running, drag the UI maker
  (Can clicked on as well), and drag it up. This will fix the problem and the test is ready to go! All of the data
  is automated, so making sure to help the participant when needed is the goal. When it gets to the AI cue, make
  sure to note that the pictures on the boxes with the item your looking for will 100% have the item in it!
  There is also no resume! If the link gets unplugged, then the experiment will stop and restart. make to sure to NOT unplug it during a session!
  Also, the next condition confused some participants. Explain beforehand that each condition starts on the floor marker (Green circle on floor).


### STUDY DATA AND PARTICIPANTS
----------------------------------------------
Located within the Participants.zip folder. The code to see how it ran is used within the analyze_participants.py file.

Condition order comes from a balanced Latin square. In the study logs the row matches participant number mod 4 (0 becomes row 4), so participants rotate through the four orders:


-----------------------------------------
Row	Order                 (blocks 1–4)	               Participants

1	No Cue, AI Agent, Item Highlight, Box Highlight	P5, P9, P13

2	Item Highlight, No Cue, Box Highlight, AI Agent	P2, P6, P10

3	Box Highlight, Item Highlight, AI Agent, No Cue	P3, P7, P11

4	AI Agent, Box Highlight, No Cue, Item Highlight	P4, P8, P12

-----------------------------------------



**Allow up to 60 minutes per participant in total.**

TO RUN ANALYSIS
---
cd analysis

python analyze_participants.py ../data/Participants > results.txt

Afterwards, it will be added to results.text!

Demo Video
----------------------------------------------
FULL EXPERIMENT - https://youtu.be/m3TI2zGKmjg

Short Video (Under 5 Minutes, does not contain full experiment) - https://youtu.be/0YhO6t33nic

Checkpoint 8 Video (How to run it without the VR) - https://youtu.be/nb51JBCTrNc

----------------------------------------------

AI USE:
----------------------------------------------
FOR THE DOCUMENT: Claude (Anthropic) Checked every each section for any format and misspell errors, suggested and verified the
order-picking references, and fixed LaTeX errors. It also was used to grab all of the raw data and used to create tables,
including each of the Figs. present within the paper. It reorganized the study description from the proposal into the
Method section. 

I used the Claude that was given to me through the course! I used it to help me make
the data for the participants and helped me generate the experiment to put it all together.
I wanted to see how far Claude could help me while still being able to make sure its my project.
----------------------------------------------














