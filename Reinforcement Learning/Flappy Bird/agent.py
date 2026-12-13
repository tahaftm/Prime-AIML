import flappy_bird_gymnasium
import torch
import gymnasium as gym
from dqn import DQN
from experience_replay import ReplayMemory
import itertools
import yaml
import torch
import torch.nn as nn
import torch.optim as optim
import random
import os
import argparse

RUNS_DIR = 'runs'
os.makedirs(RUNS_DIR, exist_ok=True)
 
## Checking for if gpu is available either apple device(mps) or nvidia GPU(cuda)
if torch.backends.mps.is_available():
    device = 'mps'
elif torch.cuda.is_available():
    device = 'cuda'
else:
    device = 'cpu'

class Agent:
    def __init__(self,params_set):
        with open("parameters.yaml", "r") as f:
            all_params_set = yaml.safe_load(f)
            params = all_params_set[params_set]

        self.alpha = params['alpha']
        self.env_id = params['env_id']
        self.epsilon_init = params['epsilon_init']
        self.epsilon_decay = params['epsilon_decay']
        self.epsilon_min = params['epsilon_min']
        self.gamma = params['gamma']
        self.mini_batch_size = params['mini_batch_size']
        self.reward_threshold = params['reward_threshold']
        self.network_sync_rate = params['network_sync_rate']
        self.replay_memory_size = params['replay_memory_size']

        self.loss_fn = nn.MSELoss()
        self.optimizer = None

        self.param_set = params_set

        self.MODEL_FILE = os.path.join(RUNS_DIR, f"{self.param_set}.pt")

    def run(self,is_training = True,  render = False):
        env = gym.make("FlappyBird-v0", render_mode="human" if render  else None)

        num_states = env.observation_space.shape[0]
        num_actions = env.action_space.n

        policy_dqn = DQN(num_states, num_actions).to(device)

        if is_training:
            memory = ReplayMemory(self.replay_memory_size)
            epsilon = self.epsilon_init
            target_dqn = DQN(num_states,num_actions).to(device)
            # copy the wt and bias from policy netwrok to target network
            target_dqn.load_state_dict(policy_dqn.state_dict())

            steps = 0

            self.optimizer = optim.Adam(policy_dqn.parameters(), lr = self.alpha)

            best_reward = float("-inf")
        else:
            ## Best policy load
            policy_dqn.load_state_dict(torch.load(self.MODEL_FILE))
            policy_dqn.eval()

        for episode in itertools.count():
            state, _ = env.reset()

            state = torch.tensor(state, dtype = torch.float,  device = device)

            episode_reward = 0
            terminated = False
            while (not terminated and episode_reward < self.reward_threshold):
                # Next action:
                # (feed the observation to your agent here)
                if is_training and random.random() < epsilon:
                    action = env.action_space.sample()
                    action = torch.tensor(action, dtype = torch.long,  device = device)
                else:
                    with torch.no_grad():
                        action = policy_dqn(state.unsqueeze(dim=0)).squeeze().argmax()

                # Processing:
                next_state, reward, terminated, _, info = env.step(action.item())

                episode_reward+=reward

                next_state = torch.tensor(next_state, dtype = torch.float,  device = device)
                reward = torch.tensor(reward, dtype = torch.float,  device = device)
                
                if is_training:
                    memory.append((state,action,next_state,reward,terminated))
                    steps+=1

                state = next_state

                # Epsilon decay
                if is_training:
                    epsilon = max(epsilon * self.epsilon_decay, self.epsilon_min)

                    if episode_reward > best_reward:
                        torch.save(policy_dqn.state_dict(), self.MODEL_FILE)
                        best_reward = episode_reward

                if is_training and len(memory) > self.mini_batch_size:
                    # get sample
                    mini_batch = memory.sample(self.mini_batch_size)
                    # optimize function
                    self.optimize(mini_batch, policy_dqn,target_dqn)
                    # sync the network
                    if steps > self.network_sync_rate:
                        target_dqn.load_state_dict(policy_dqn.state_dict())
                        steps = 0

            print(f"For episode: {episode+1}, Total reward: {episode_reward}")                        
        # env.close() 
    
    def optimize(self,mini_batch, policy_dqn,target_dqn):
        # get batch of experiences
        states, actions, next_states, rewards, terminations = zip(*mini_batch)
        states = torch.stack(states)
        actions = torch.stack(actions)
        next_states = torch.stack(next_states)
        rewards = torch.stack(rewards)
        terminations = torch.tensor(terminations, dtype=torch.float, device=device)
        with torch.no_grad():
            target_q = rewards + (1-terminations) * self.gamma * target_dqn(next_states).max(dim=1)[0]


        current_q = policy_dqn(states).gather(dim=1, index=actions.unsqueeze(dim=1)).squeeze()
        loss = self.loss_fn(current_q,target_q)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Train or test model")
    parser.add_argument('hyperparameters', help='')
    parser.add_argument('--train', help = 'Training mode', action='store_true')
    args = parser.parse_args()

    dql = Agent(params_set=args.hyperparameters)

    if args.train:
        dql.run(is_training=True)
    else:
        dql.run(is_training=False, render = True)