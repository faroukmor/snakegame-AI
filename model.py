import os

import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
import numpy as np

class Linear_QNet(nn.Module):
    """Feed-forward neural network with two hidden layers used to predict Q-values."""

    def __init__(self, input_size, hidden_size, output_size):
        super().__init__()
        self.l1 = nn.Linear(input_size,hidden_size)
        self.h_layer = nn.Linear(hidden_size, hidden_size)
        self.l2 = nn.Linear(hidden_size,output_size)
        
    def forward(self, x):
        x = F.relu(self.l1(x))
        x = F.relu(self.h_layer(x))
        x = self.l2(x)
        return x

    def save(self, file_name='model.pth'):
        model_folder_path = './model'
        if not os.path.exists(model_folder_path):
            os.makedirs(model_folder_path)
    
        if not os.path.isabs(file_name):
            file_name = os.path.join(model_folder_path, file_name)
        torch.save(self.state_dict(), file_name)
    
    def load(self, file_path=None):
        if file_path is None:
            file_path = os.path.join('./model', 'model.pth')
        if os.path.exists(file_path):
            self.load_state_dict(torch.load(file_path, map_location='cpu'))
            print(f"Model loaded from {file_path}")
        else:
            print(f"No saved model found at {file_path}. Starting fresh.")

    
class QTrainer:
    """Training helper that performs the Deep Q-Learning update step."""

    def __init__(self, model, lr, gamma):

        self.model = model
        self.lr = lr
        self.gamma = gamma
        self.optimizer = optim.Adam(model.parameters(), lr=self.lr)
        self.criterion = nn.MSELoss()

    def train_step(self, state, action, reward, next_state, done):
        
        state = torch.tensor(np.asarray(state), dtype=torch.float)
        next_state = torch.tensor(np.asarray(next_state), dtype=torch.float)
        action = torch.tensor(np.asarray(action), dtype=torch.long)
        reward = torch.tensor(np.asarray(reward), dtype=torch.float)               # (n,)
        
        if len(state.shape) == 1:
            # Add batch dimension for a single sample: (1, x)
            state = torch.unsqueeze(state, 0)
            next_state = torch.unsqueeze(next_state, 0)
            action = torch.unsqueeze(action, 0)
            reward = torch.unsqueeze(reward, 0)
            done = (done, )
        
        # Q-values predicted for the current states
        pred = self.model(state)

        # Copy predictions so only the value of the taken action is updated
        target = pred.clone()
        for idx in range(len(done)):
            # Terminal state: the target is only the immediate reward
            Q_new = reward[idx]
            if not done[idx]:
                # Non-terminal: Q_new = r + gamma * max(Q(next_state))
                Q_new = reward[idx] + self.gamma * torch.max(self.model(next_state[idx]))
            # Store Q_new in the entry of the action that was actually taken
            target[idx][torch.argmax(action[idx]).item()] = Q_new

        self.optimizer.zero_grad()
        loss = self.criterion(target, pred)  # MSE between predictions and targets
        loss.backward()
        
        self.optimizer.step()
