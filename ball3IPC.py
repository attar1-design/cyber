import multiprocessing
import random
import time
import math


def print_proc(print_q):
    """
        Printer process.

        Runs forever and prints every message that arrives in print_q.
        Having a single process do all the printing keeps the output
        from different processes from getting mixed up.

        Args:
            print_q (multiprocessing.Queue): queue of strings to print.
    """
    while True:
        print(print_q.get())





def check_collision(q, qValid, print_q):
    """
        Validate ball messages and forward them to the drawing loop.

        Reads (color, pos, num_ball) from q:
          - color is RGB: draw the ball, moving it if it overlaps another.
          - color == 0: erase the ball from its last position.
          - pos is None: the ball finished, print the ball count.
        Sends (color, pos) to qValid (color == 0 means erase).
        """
    positions = {}  # [num_ball] = [pos]
    while True:
        color, pos, num_ball = q.get()

        if pos is None:
            print_q.put(f"there are {int(len(positions) + 1)} balls")
            continue

        if color == 0 and num_ball in positions.keys():
            qValid.put((0, positions[num_ball]))
            del positions[num_ball]
            continue

        if positions:
            isColided = True
            while isColided:
                isColided = False
                for p in positions.values():
                    distance = math.hypot(pos[0] - p[0], pos[1] - p[1])
                    if distance < 60:
                        x = random.randint(30, 770)
                        y = random.randint(30, 570)
                        pos = [x, y]
                        isColided = True
                        break
        qValid.put((color, pos))
        positions[num_ball] = pos

    print_q.put(f"collision done! ")


def create_ball(num_ball, q, print_q, ):
    """
        Ball process: draw at a random position, wait 1s, erase.
        Repeats 1-10 times, then sends (0, None, num_ball) to signal it finished.
    """
    print_q.put(f"ball {num_ball} has been created")

    color = (
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(0, 255)
    )

    times = random.randint(1, 10)
    for i in range(times):
        x = random.randint(30, 770)
        y = random.randint(30, 570)
        pos = [x, y]
        q.put((color, pos, num_ball))

        time.sleep(1)
        q.put((0, pos, num_ball))

    q.put((0, None, num_ball))
    print_q.put(f"ball {num_ball} has been deleted")


if __name__ == '__main__':
    import pygame

    print_q = multiprocessing.Queue()
    q = multiprocessing.Queue()
    qValid = multiprocessing.Queue()
    printing_time = multiprocessing.Process(target=print_proc, args=(print_q,))
    printing_time.start()

    while True:
        try:
            num_balls = int(input("enter number of balls to draw (max is 10) "))
        except ValueError:
            print("please enter a number")
            continue

        if 1 <= num_balls <= 10:
            break
        print("number must be between 1 and 10")

        print("invalid input")


    collision_proc = multiprocessing.Process(target=check_collision, args=(q, qValid, print_q,))
    collision_proc.start()

    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    screen.fill(0)
    pygame.display.set_caption("Circle")

    ball_processes = []
    for i in range(1, num_balls+1):
        process = multiprocessing.Process(target=create_ball, args=(i,q,print_q,))
        process.start()
        ball_processes.append(process)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if not qValid.empty():
            color, pos = qValid.get()
            pygame.draw.circle(screen, color, pos, 30)
            pygame.display.flip()

        if not any(p.is_alive() for p in ball_processes) and qValid.empty():
            running = False


    for p in ball_processes:
        p.terminate()
    collision_proc.terminate()
    printing_time.terminate()

    pygame.quit()