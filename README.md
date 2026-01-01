# People exit detection
People exit detection is a project made for the subject Cloud Computing for AI. It captures frames of certain people which are visible in frame, the moment someone leaves the frame it's sent to the cloud. The captured frames are then displayed on a sidebar with the id and the timestamp of the person who exited the frame.

## Stack
### Backend
- Fastapi

### Frontend
- Basic html which streams and detects people in real time
- Basic css for the layout
- Javascript async functions to make http requests (such as post / get)

### Cloud
- Firestore for config of camera
- Firestore for exits
- Firestore to save the predicted exits of an hour
- Cloud funcitons to trigger prediction exits
- Model running on the cloud to predict exits in a certain hour
