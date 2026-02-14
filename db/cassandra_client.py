from cassandra.cluster import Cluster

def get_cassandra_session():
    cluster = Cluster(["localhost"])
    return cluster.connect("securite_routiere")
